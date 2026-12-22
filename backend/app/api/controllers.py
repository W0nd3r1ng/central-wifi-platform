from fastapi import APIRouter, HTTPException

from app.core.controller_registry import ControllerNotRegisteredError
from app.services.controller_service import controller_service


router = APIRouter(prefix="/api/controllers", tags=["Controllers"])


@router.get("/{controller_id}/sites")
async def get_controller_sites(controller_id: str):
    try:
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
async def get_controller_devices(controller_id: str, site_id: str):
    try:
        return await controller_service.get_normalized_devices(
            controller_id,
            site_id,
        )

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
async def get_controller_clients(controller_id: str, site_id: str):
    try:
        return await controller_service.get_normalized_clients(
            controller_id,
            site_id,
        )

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
