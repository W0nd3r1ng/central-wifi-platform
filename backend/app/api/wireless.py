from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth import authorize_organization, get_current_user
from app.core.database import get_db
from app.models import Controller, Role, User
from app.core.controller_registry import ControllerNotRegisteredError
from app.services.controller_service import controller_service

router = APIRouter(prefix="/api/wireless", tags=["Wireless"])


@router.get("/controllers/{controller_id}/sites/{site_id}")
async def get_wireless_networks(
    controller_id: str,
    site_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict[str, object]:
    controller = db.get(Controller, controller_id)
    if not controller:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller not found.")
    authorize_organization(user, controller.organization_id)
    try:
        adapter = controller_service.resolve_adapter(controller_id, db)
        networks = await adapter.get_wireless_networks(site_id)
        return {"freshness": "live", "capabilities": adapter.capabilities, "networks": networks}
    except ControllerNotRegisteredError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller adapter is not registered.")
    except NotImplementedError as exc:
        raise HTTPException(status.HTTP_501_NOT_IMPLEMENTED, str(exc)) from exc


@router.patch("/controllers/{controller_id}/sites/{site_id}/networks/{network_id}")
async def update_wireless_network(
    controller_id: str,
    site_id: str,
    network_id: str,
    payload: dict[str, object],
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict[str, object]:
    if user.role not in {Role.PLATFORM_ADMIN.value, Role.ORGANIZATION_ADMIN.value, Role.ORGANIZATION_OPERATOR.value}:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Wireless configuration permission denied.")
    controller = db.get(Controller, controller_id)
    if not controller:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Controller not found.")
    authorize_organization(user, controller.organization_id)
    try:
        adapter = controller_service.resolve_adapter(controller_id, db)
        return await adapter.configure_wireless_network(site_id, network_id, payload)
    except NotImplementedError as exc:
        raise HTTPException(status.HTTP_501_NOT_IMPLEMENTED, str(exc)) from exc
