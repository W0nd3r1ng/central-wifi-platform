import unittest
from unittest.mock import AsyncMock, Mock

from app.adapters.base import BaseControllerAdapter
from app.core.controller_registry import (
    ControllerAlreadyRegisteredError,
    ControllerNotRegisteredError,
    ControllerRegistry,
)
from app.services.controller_service import ControllerService


class MockAdapter(BaseControllerAdapter):
    def __init__(self) -> None:
        self.vendor = "mock"
        self.capabilities = {}
        self.check_health = AsyncMock(return_value={"available": True, "status": "healthy"})
        self.get_sites = AsyncMock(return_value={"result": []})
        self.get_devices = AsyncMock(return_value={"result": []})
        self.get_clients = AsyncMock(return_value={"result": []})
        self.normalize_sites = Mock(return_value=[])
        self.normalize_devices = Mock(return_value=[])
        self.normalize_clients = Mock(return_value=[])

    async def check_health(self) -> dict:
        return {"available": True, "status": "healthy"}

    async def get_sites(self) -> dict:
        raise NotImplementedError

    async def get_devices(self, site_id: str) -> dict:
        raise NotImplementedError

    def normalize_sites(self, raw: dict, controller_id: str) -> list:
        raise NotImplementedError

    def normalize_devices(self, raw: dict, site_id: str) -> list:
        raise NotImplementedError

    async def get_clients(self, site_id: str) -> dict:
        raise NotImplementedError

    def normalize_clients(self, raw: dict, site_id: str) -> list:
        raise NotImplementedError


class ControllerRegistryTests(unittest.TestCase):
    def test_register_and_retrieve_adapter(self) -> None:
        registry = ControllerRegistry()
        adapter = MockAdapter()

        registry.register("mock", adapter)

        self.assertIs(registry.get("mock"), adapter)

    def test_prevent_duplicate_registration(self) -> None:
        registry = ControllerRegistry()
        registry.register("mock", MockAdapter())

        with self.assertRaises(ControllerAlreadyRegisteredError):
            registry.register("mock", MockAdapter())

    def test_unknown_controller_identifier(self) -> None:
        registry = ControllerRegistry()

        with self.assertRaises(ControllerNotRegisteredError):
            registry.get("unknown")


class ControllerServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_get_sites_through_registry(self) -> None:
        registry = ControllerRegistry()
        adapter = MockAdapter()
        adapter.get_sites.return_value = {"result": [{"siteId": "site-1"}]}
        registry.register("mock", adapter)

        result = await ControllerService(registry).get_sites("mock")

        self.assertEqual(result, {"result": [{"siteId": "site-1"}]})
        adapter.get_sites.assert_awaited_once_with()

    async def test_get_devices_through_registry(self) -> None:
        registry = ControllerRegistry()
        adapter = MockAdapter()
        adapter.get_devices.return_value = {"result": [{"deviceId": "device-1"}]}
        registry.register("mock", adapter)

        result = await ControllerService(registry).get_devices(
            "mock",
            "site-1",
        )

        self.assertEqual(result, {"result": [{"deviceId": "device-1"}]})
        adapter.get_devices.assert_awaited_once_with("site-1")

    async def test_get_normalized_sites_through_registry(self) -> None:
        from app.schemas.site import Site

        registry = ControllerRegistry()
        adapter = MockAdapter()
        raw_sites = {"result": {"data": [{"siteId": "site-1"}]}}
        normalized_sites = [
            Site(
                id="site-1",
                name="Test",
                vendor="omada",
                controller_id="mock",
            )
        ]
        adapter.get_sites.return_value = raw_sites
        adapter.normalize_sites.return_value = normalized_sites
        registry.register("mock", adapter)

        result = await ControllerService(registry).get_normalized_sites("mock")

        self.assertEqual(result, normalized_sites)
        adapter.get_sites.assert_awaited_once_with()
        adapter.normalize_sites.assert_called_once_with(raw_sites, "mock")

    async def test_get_normalized_devices_through_registry(self) -> None:
        from app.schemas.device import Device

        registry = ControllerRegistry()
        adapter = MockAdapter()
        raw_devices = {"result": [{"deviceId": "device-1"}]}
        normalized_devices = [
            Device(
                id="device-1",
                name="Device",
                vendor="omada",
                type="unknown",
                site_id="site-1",
            )
        ]
        adapter.get_devices.return_value = raw_devices
        adapter.normalize_devices.return_value = normalized_devices
        registry.register("mock", adapter)

        result = await ControllerService(registry).get_normalized_devices(
            "mock",
            "site-1",
        )

        self.assertEqual(result, normalized_devices)
        adapter.get_devices.assert_awaited_once_with("site-1")
        adapter.normalize_devices.assert_called_once_with(
            raw_devices,
            "site-1",
        )

    async def test_get_normalized_clients_through_registry(self) -> None:
        from app.schemas.client import Client

        registry = ControllerRegistry()
        adapter = MockAdapter()
        raw_clients = {"result": [{"mac": "AA-BB-CC-DD-EE-FF"}]}
        normalized_clients = [
            Client(
                id="AA-BB-CC-DD-EE-FF",
                name="AA-BB-CC-DD-EE-FF",
                mac_address="AA:BB:CC:DD:EE:FF",
                vendor="omada",
                site_id="site-1",
            )
        ]
        adapter.get_clients.return_value = raw_clients
        adapter.normalize_clients.return_value = normalized_clients
        registry.register("mock", adapter)

        result = await ControllerService(registry).get_normalized_clients(
            "mock",
            "site-1",
        )

        self.assertEqual(result, normalized_clients)
        adapter.get_clients.assert_awaited_once_with("site-1")
        adapter.normalize_clients.assert_called_once_with(
            raw_clients,
            "site-1",
        )


if __name__ == "__main__":
    unittest.main()
