from app.adapters.base import BaseControllerAdapter
from app.schemas.client import Client
from app.schemas.device import Device
from app.schemas.site import Site


class UnsupportedVendorAdapter(BaseControllerAdapter):
    def __init__(self, vendor: str) -> None:
        self.vendor = vendor
        self.capabilities = {
            "health": False,
            "sites": False,
            "devices": False,
            "clients": False,
            "wireless": False,
            "configuration": False,
        }

    async def check_health(self) -> dict:
        return {"available": False, "status": "unverified", "error": "Vendor API integration is not implemented."}

    async def get_sites(self) -> dict:
        raise NotImplementedError("Live UniFi/MikroTik/OpenWrt integration requires verified credentials and API access.")

    async def get_devices(self, site_id: str) -> dict:
        raise NotImplementedError("Live device retrieval is not implemented for this vendor.")

    async def get_clients(self, site_id: str) -> dict:
        raise NotImplementedError("Live client retrieval is not implemented for this vendor.")

    def normalize_sites(self, raw: dict, controller_id: str) -> list[Site]:
        return []

    def normalize_devices(self, raw: dict, site_id: str) -> list[Device]:
        return []

    def normalize_clients(self, raw: dict, site_id: str) -> list[Client]:
        return []