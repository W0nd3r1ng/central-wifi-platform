from typing import Any

from app.adapters.base import BaseControllerAdapter
from app.adapters.omada.client import OmadaClient
from app.core.controller_registry import ControllerRegistry
from app.schemas.client import Client
from app.schemas.device import Device
from app.schemas.site import Site


OMADA_CONTROLLER_ID = "omada"


class ControllerService:
    def __init__(self, registry: ControllerRegistry) -> None:
        self.registry = registry

    async def get_sites(self, controller_id: str) -> dict[str, Any]:
        adapter = self.registry.get(controller_id)
        return await adapter.get_sites()

    async def get_normalized_sites(
        self,
        controller_id: str,
    ) -> list[Site]:
        adapter = self.registry.get(controller_id)
        raw_sites = await adapter.get_sites()
        return adapter.normalize_sites(raw_sites, controller_id)

    async def get_devices(
        self,
        controller_id: str,
        site_id: str,
    ) -> dict[str, Any]:
        adapter = self.registry.get(controller_id)
        return await adapter.get_devices(site_id)

    async def get_normalized_devices(
        self,
        controller_id: str,
        site_id: str,
    ) -> list[Device]:
        adapter = self.registry.get(controller_id)
        raw_devices = await adapter.get_devices(site_id)
        return adapter.normalize_devices(raw_devices, site_id)

    async def get_normalized_clients(
        self,
        controller_id: str,
        site_id: str,
    ) -> list[Client]:
        adapter = self.registry.get(controller_id)
        raw_clients = await adapter.get_clients(site_id)
        return adapter.normalize_clients(raw_clients, site_id)

    async def check_health(self, controller_id: str) -> dict[str, Any]:
        adapter = self.registry.get(controller_id)
        if not hasattr(adapter, "check_health"):
            return {"available": False, "status": "unsupported", "error": "Health check not implemented."}
        return await adapter.check_health()


controller_registry = ControllerRegistry()
controller_registry.register(OMADA_CONTROLLER_ID, OmadaClient())
controller_service = ControllerService(controller_registry)
