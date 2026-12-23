from abc import ABC, abstractmethod
from typing import Any

from app.schemas.client import Client
from app.schemas.device import Device
from app.schemas.site import Site


class BaseControllerAdapter(ABC):
    vendor: str
    capabilities: dict[str, bool] = {}

    async def get_wireless_networks(self, site_id: str) -> list[dict[str, Any]]:
        if not self.capabilities.get("wireless", False):
            raise NotImplementedError("Wireless network retrieval is not supported by this controller.")
        raise NotImplementedError

    async def configure_wireless_network(self, site_id: str, network_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self.capabilities.get("configuration", False):
            raise NotImplementedError("Wireless configuration is not supported by this controller.")
        raise NotImplementedError

    @abstractmethod
    async def check_health(self) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def get_sites(self) -> dict[str, Any]:
        """Retrieve raw site data from the controller."""
        raise NotImplementedError

    @abstractmethod
    async def get_devices(self, site_id: str) -> dict[str, Any]:
        """Retrieve raw device data for a controller site."""
        raise NotImplementedError

    @abstractmethod
    def normalize_sites(
        self,
        raw: dict[str, Any],
        controller_id: str,
    ) -> list[Site]:
        """Normalize vendor-specific site data into unified Site objects."""
        raise NotImplementedError

    @abstractmethod
    def normalize_devices(
        self,
        raw: dict[str, Any],
        site_id: str,
    ) -> list[Device]:
        """Normalize vendor-specific device data into unified Device objects."""
        raise NotImplementedError

    @abstractmethod
    async def get_clients(self, site_id: str) -> dict[str, Any]:
        """Retrieve raw client data for a controller site."""
        raise NotImplementedError

    @abstractmethod
    def normalize_clients(
        self,
        raw: dict[str, Any],
        site_id: str,
    ) -> list[Client]:
        """Normalize vendor-specific client data into unified Client objects."""
        raise NotImplementedError
