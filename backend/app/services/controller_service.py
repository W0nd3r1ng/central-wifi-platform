from typing import Any

from app.adapters.base import BaseControllerAdapter
from app.adapters.omada.client import OmadaClient
from app.core.adapter_factory import build_adapter
from app.core.controller_registry import ControllerRegistry
from app.core.controller_registry import ControllerNotRegisteredError
from app.models import Controller
from sqlalchemy.orm import Session
from app.schemas.client import Client
from app.schemas.device import Device
from app.schemas.site import Site


OMADA_CONTROLLER_ID = "omada"


class ControllerService:
    def __init__(self, registry: ControllerRegistry) -> None:
        self.registry = registry

    def resolve_adapter(
        self,
        controller_id: str,
        db: Session | None = None,
    ) -> BaseControllerAdapter:
        if db is not None:
            controller = db.get(Controller, controller_id)
            if not controller:
                raise ControllerNotRegisteredError(
                    f"Controller '{controller_id}' is not registered."
                )
            signature = (
                controller.vendor,
                controller.enabled,
                controller.address,
                controller.credentials_encrypted or "",
                controller.connection_settings or "",
            )
            if (
                self.registry.get_signature(controller_id) == signature
                and self.registry.contains(controller_id)
            ):
                return self.registry.get(controller_id)
            adapter = build_adapter(controller)
            self.registry.register_with_signature(
                controller_id,
                adapter,
                signature,
            )
            return adapter
        return self.registry.get(controller_id)

    async def get_sites(
        self,
        controller_id: str,
        db: Session | None = None,
    ) -> dict[str, Any]:
        adapter = self.resolve_adapter(controller_id, db)
        return await adapter.get_sites()

    async def get_normalized_sites(
        self,
        controller_id: str,
        db: Session | None = None,
    ) -> list[Site]:
        adapter = self.resolve_adapter(controller_id, db)
        raw_sites = await adapter.get_sites()
        return adapter.normalize_sites(raw_sites, controller_id)

    async def get_devices(
        self,
        controller_id: str,
        site_id: str,
        db: Session | None = None,
    ) -> dict[str, Any]:
        adapter = self.resolve_adapter(controller_id, db)
        return await adapter.get_devices(site_id)

    async def get_normalized_devices(
        self,
        controller_id: str,
        site_id: str,
        db: Session | None = None,
    ) -> list[Device]:
        adapter = self.resolve_adapter(controller_id, db)
        raw_devices = await adapter.get_devices(site_id)
        return adapter.normalize_devices(raw_devices, site_id)

    async def get_normalized_clients(
        self,
        controller_id: str,
        site_id: str,
        db: Session | None = None,
    ) -> list[Client]:
        adapter = self.resolve_adapter(controller_id, db)
        raw_clients = await adapter.get_clients(site_id)
        return adapter.normalize_clients(raw_clients, site_id)

    async def check_health(
        self,
        controller_id: str,
        db: Session | None = None,
    ) -> dict[str, Any]:
        adapter = self.resolve_adapter(controller_id, db)
        if not hasattr(adapter, "check_health"):
            return {"available": False, "status": "unsupported", "error": "Health check not implemented."}
        return await adapter.check_health()


controller_registry = ControllerRegistry()
controller_registry.register(OMADA_CONTROLLER_ID, OmadaClient())
controller_service = ControllerService(controller_registry)
