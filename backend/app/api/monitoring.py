from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.auth import authorize_organization, get_current_user
from app.core.database import get_db
from app.models import Controller, User
from app.core.controller_registry import ControllerNotRegisteredError
from app.services.controller_service import controller_service

router = APIRouter(prefix="/api/monitoring", tags=["Monitoring"])


@router.get("/overview")
async def monitoring_overview(
    organization_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict[str, object]:
    controllers = list(db.query(Controller))
    if organization_id is not None:
        authorize_organization(user, organization_id)
        controllers = [item for item in controllers if item.organization_id == organization_id]
    elif user.role != "platform_admin":
        controllers = [item for item in controllers if item.organization_id == user.organization_id]

    collected_at = datetime.now(timezone.utc)
    controller_health: list[dict[str, object]] = []
    total_devices = 0
    online_devices = 0
    offline_devices = 0
    connected_clients = 0
    site_summaries: list[dict[str, object]] = []

    for controller in controllers:
        if not controller.enabled:
            controller_health.append({"id": controller.id, "status": "disabled", "available": False, "freshness": "unavailable", "collected_at": collected_at.isoformat()})
            continue
        try:
            health = await controller_service.check_health(controller.id, db)
            controller.status = "healthy" if health["available"] else "unavailable"
            controller.last_error = str(health["error"]) if health.get("error") else None
            if health["available"]:
                controller.last_successful_communication = collected_at
            db.commit()
        except ControllerNotRegisteredError:
            health = {"available": False, "status": "unavailable", "error": "Adapter is not registered."}
        controller_health.append({"id": controller.id, **health, "freshness": "live" if health["available"] else "unavailable", "collected_at": collected_at.isoformat()})

        if not health.get("available"):
            continue
        try:
            sites = await controller_service.get_normalized_sites(controller.id, db)
            for site in sites:
                devices = await controller_service.get_normalized_devices(controller.id, site.id, db)
                clients = await controller_service.get_normalized_clients(controller.id, site.id, db)
                online = sum(1 for device in devices if device.status == "online")
                offline = sum(1 for device in devices if device.status == "offline")
                unknown = len(devices) - online - offline
                total_devices += len(devices)
                online_devices += online
                offline_devices += offline
                connected_clients += sum(1 for client in clients if client.status == "connected")
                site_summaries.append({
                    "controller_id": controller.id,
                    "site_id": site.id,
                    "site_name": site.name,
                    "total_devices": len(devices),
                    "online_devices": online,
                    "offline_devices": offline,
                    "unknown_status_devices": unknown,
                    "connected_clients": sum(1 for client in clients if client.status == "connected"),
                    "freshness": "live",
                    "collected_at": collected_at.isoformat(),
                })
        except Exception as exc:
            controller_health[-1]["error"] = str(exc)
            controller_health[-1]["freshness"] = "unavailable"

    return {
        "collected_at": collected_at.isoformat(),
        "freshness": "live",
        "controller_count": len(controllers),
        "controller_health": controller_health,
        "total_devices": total_devices,
        "online_devices": online_devices,
        "offline_devices": offline_devices,
        "unknown_status_devices": total_devices - online_devices - offline_devices,
        "connected_clients": connected_clients,
        "sites": site_summaries,
    }
