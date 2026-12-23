import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.controller_registry import ControllerNotRegisteredError
from app.services.controller_service import controller_service
from app.core.auth import authorize_organization, get_current_user
from app.core.database import get_db
from app.core.security import encrypt_credentials
from app.core.adapter_factory import IncompleteControllerConfigError, UnsupportedVendorError
from app.models import Controller, Role, User
from app.schemas.platform import ControllerCreate, ControllerOut, ControllerUpdate


router = APIRouter(prefix="/api/controllers", tags=["Controllers"])


@router.get("/capabilities")
def controller_capabilities() -> dict[str, object]:
    from app.adapters.omada.client import OmadaClient
    return {
        "omada": OmadaClient.capabilities,
        "unifi": {"health": False, "sites": False, "devices": False, "clients": False, "wireless": False, "configuration": False},
        "mikrotik": {"health": False, "sites": False, "devices": False, "clients": False, "wireless": False, "configuration": False},
        "openwrt": {"health": False, "sites": False, "devices": False, "clients": False, "wireless": False, "configuration": False},
    }


@router.get("", response_model=list[ControllerOut])
def list_controllers(
    organization_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[Controller]:
    statement = select(Controller)
    if organization_id is not None:
        authorize_organization(_, organization_id)
        statement = statement.where(Controller.organization_id == organization_id)
    elif _.role != Role.PLATFORM_ADMIN.value:
        statement = statement.where(Controller.organization_id == _.organization_id)
    return list(db.scalars(statement).all())


@router.post("", response_model=ControllerOut, status_code=status.HTTP_201_CREATED)
def register_controller(
    payload: ControllerCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Controller:
    authorize_organization(user, payload.organization_id)
    if payload.vendor not in {"omada", "unifi", "mikrotik", "openwrt"}:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Unsupported vendor.")
    if db.get(Controller, payload.id):
        raise HTTPException(status.HTTP_409_CONFLICT, "Controller identifier already exists.")
    encrypted = None
    if payload.credentials:
        try:
            encrypted = encrypt_credentials(json.dumps(payload.credentials))
        except RuntimeError as exc:
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(exc)) from exc
    controller = Controller(
        id=payload.id,
        organization_id=payload.organization_id,
        name=payload.name,
        vendor=payload.vendor,
        address=payload.address,
        enabled=payload.enabled,
        verify_ssl=payload.verify_ssl,
        credentials_encrypted=encrypted,
        connection_settings=json.dumps(payload.connection_settings) if payload.connection_settings else None,
    )
    db.add(controller)
    db.commit()
    db.refresh(controller)
    return controller


@router.get("/{controller_id}", response_model=ControllerOut)
def get_controller(
    controller_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Controller:
    controller = db.get(Controller, controller_id)
    if not controller:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller not found.")
    authorize_organization(user, controller.organization_id)
    return controller


@router.patch("/{controller_id}", response_model=ControllerOut)
def update_controller(
    controller_id: str,
    payload: ControllerUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Controller:
    controller = db.get(Controller, controller_id)
    if not controller:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller not found.")
    authorize_organization(user, controller.organization_id)
    for field in ("name", "address", "enabled", "verify_ssl"):
        value = getattr(payload, field)
        if value is not None:
            setattr(controller, field, value)
    if payload.credentials is not None:
        try:
            controller.credentials_encrypted = encrypt_credentials(json.dumps(payload.credentials))
        except RuntimeError as exc:
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(exc)) from exc
    if payload.connection_settings is not None:
        controller.connection_settings = json.dumps(payload.connection_settings)
    db.commit()
    db.refresh(controller)
    controller_service.registry.remove(controller_id)
    return controller


@router.delete("/{controller_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_controller(
    controller_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    controller = db.get(Controller, controller_id)
    if not controller:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller not found.")
    authorize_organization(user, controller.organization_id)
    db.delete(controller)
    db.commit()
    controller_service.registry.remove(controller_id)


@router.post("/{controller_id}/test")
async def test_controller_connection(
    controller_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict[str, object]:
    controller = db.get(Controller, controller_id)
    if not controller:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller not found.")
    authorize_organization(user, controller.organization_id)
    try:
        result = await controller_service.check_health(controller_id, db)
        controller.status = "healthy" if result["available"] else "unavailable"
        controller.last_error = str(result["error"]) if result["error"] else None
        if result["available"]:
            controller.last_successful_communication = datetime.now(timezone.utc)
        db.commit()
        return {
            **result,
            "collected_at": datetime.now(timezone.utc).isoformat(),
        }
    except ControllerNotRegisteredError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller adapter is not registered.")
    except (IncompleteControllerConfigError, UnsupportedVendorError) as exc:
        controller.status = "unavailable"
        controller.last_error = str(exc)
        db.commit()
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Controller configuration is invalid.") from exc
    except Exception as exc:
        controller.status = "unavailable"
        controller.last_error = "Unable to complete the controller health check."
        db.commit()
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "Unable to complete the controller health check.") from exc


@router.get("/{controller_id}/sites")
async def get_controller_sites(
    controller_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if isinstance(db, Session):
        controller = db.get(Controller, controller_id)
        if not controller:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller not found.")
        authorize_organization(user, controller.organization_id)
    try:
        if isinstance(db, Session):
            return await controller_service.get_normalized_sites(controller_id, db)
        return await controller_service.get_normalized_sites(controller_id)

    except ControllerNotRegisteredError:
        raise HTTPException(
            status_code=404,
            detail=f"Controller '{controller_id}' is not registered.",
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve sites from the controller.",
        )


@router.get("/{controller_id}/sites/{site_id}/devices")
async def get_controller_devices(
    controller_id: str,
    site_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if isinstance(db, Session):
        controller = db.get(Controller, controller_id)
        if not controller:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller not found.")
        authorize_organization(user, controller.organization_id)
    try:
        if isinstance(db, Session):
            return await controller_service.get_normalized_devices(controller_id, site_id, db)
        return await controller_service.get_normalized_devices(controller_id, site_id)

    except ControllerNotRegisteredError:
        raise HTTPException(
            status_code=404,
            detail=f"Controller '{controller_id}' is not registered.",
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve or normalize devices.",
        )


@router.get("/{controller_id}/sites/{site_id}/clients")
async def get_controller_clients(
    controller_id: str,
    site_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if isinstance(db, Session):
        controller = db.get(Controller, controller_id)
        if not controller:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller not found.")
        authorize_organization(user, controller.organization_id)
    try:
        if isinstance(db, Session):
            return await controller_service.get_normalized_clients(controller_id, site_id, db)
        return await controller_service.get_normalized_clients(controller_id, site_id)

    except ControllerNotRegisteredError:
        raise HTTPException(
            status_code=404,
            detail=f"Controller '{controller_id}' is not registered.",
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve or normalize clients.",
        )
