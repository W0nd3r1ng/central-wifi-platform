
from fastapi import APIRouter, HTTPException

from app.adapters.omada.mapper import normalize_device
from app.services.controller_service import (
    OMADA_CONTROLLER_ID,
    controller_service,
)

router = APIRouter(prefix="/api/omada", tags=["Omada"])


@router.get("/sites")
async def get_sites():
    try:
        return await controller_service.get_sites(OMADA_CONTROLLER_ID)

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve sites from Omada Controller."
        )

@router.get("/sites/{site_id}/devices")
async def get_devices(site_id: str):
    try:
        response = await controller_service.get_devices(
            OMADA_CONTROLLER_ID,
            site_id,
        )

        devices = response.get("result", [])

        return [
            normalize_device(device, site_id)
            for device in devices
        ]

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve or normalize Omada devices."
        )