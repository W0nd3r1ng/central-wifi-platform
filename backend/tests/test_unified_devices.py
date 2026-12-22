import unittest
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException

from app.adapters.omada.mapper import (
    normalize_device,
    normalize_device_status,
    normalize_device_type,
)
from app.api.controllers import get_controller_devices
from app.core.controller_registry import ControllerNotRegisteredError
from app.schemas.device import Device


class DeviceSchemaTests(unittest.TestCase):
    def test_device_schema_validation(self) -> None:
        device = Device(
            id="device-1",
            name="Test",
            vendor="omada",
            type="unknown",
        )

        self.assertEqual(device.id, "device-1")
        self.assertEqual(device.status, "unknown")


class OmadaDeviceNormalizationTests(unittest.TestCase):
    def test_normalize_device_maps_available_fields(self) -> None:
        raw = {
            "deviceId": "device-1",
            "name": "AP",
            "type": "eap",
            "model": "EAP670",
            "ip": "192.168.1.10",
            "mac": "AA-BB-CC-DD-EE-FF",
            "status": "online",
            "firmwareVersion": "1.2.3",
            "uptime": 3600,
        }

        device = normalize_device(raw, "site-1")

        self.assertEqual(device.id, "device-1")
        self.assertEqual(device.name, "AP")
        self.assertEqual(device.vendor, "omada")
        self.assertEqual(device.type, "access_point")
        self.assertEqual(device.model, "EAP670")
        self.assertEqual(device.ip_address, "192.168.1.10")
        self.assertEqual(device.mac_address, "AA-BB-CC-DD-EE-FF")
        self.assertEqual(device.status, "online")
        self.assertEqual(device.firmware_version, "1.2.3")
        self.assertEqual(device.uptime, 3600)
        self.assertEqual(device.site_id, "site-1")

    def test_normalize_device_handles_missing_optional_fields(self) -> None:
        device = normalize_device(
            {"deviceId": "device-1"},
            "site-1",
        )

        self.assertEqual(device.name, "device-1")
        self.assertEqual(device.type, "unknown")
        self.assertEqual(device.status, "unknown")
        self.assertIsNone(device.model)

    def test_normalize_device_rejects_missing_identifier(self) -> None:
        with self.assertRaises(ValueError):
            normalize_device({"name": "Test"}, "site-1")

    def test_unverified_numeric_values_remain_unknown(self) -> None:
        self.assertEqual(normalize_device_type(1), "unknown")
        self.assertEqual(normalize_device_status(1), "unknown")
        self.assertEqual(normalize_device_status("0"), "unknown")

    def test_common_text_types_and_statuses(self) -> None:
        self.assertEqual(normalize_device_type("switch"), "switch")
        self.assertEqual(normalize_device_type("gateway"), "gateway")
        self.assertEqual(normalize_device_type("router"), "router")
        self.assertEqual(normalize_device_status("offline"), "offline")


class UnifiedDeviceRouteTests(unittest.IsolatedAsyncioTestCase):
    async def test_vendor_independent_route_returns_devices(self) -> None:
        devices = [
            Device(
                id="device-1",
                name="Test",
                vendor="omada",
                type="unknown",
                site_id="site-1",
            )
        ]

        with patch(
            "app.api.controllers.controller_service.get_normalized_devices",
            new=AsyncMock(return_value=devices),
        ) as get_devices_mock:
            result = await get_controller_devices("omada", "site-1")

        self.assertEqual(result, devices)
        get_devices_mock.assert_awaited_once_with("omada", "site-1")

    async def test_empty_device_inventory(self) -> None:
        with patch(
            "app.api.controllers.controller_service.get_normalized_devices",
            new=AsyncMock(return_value=[]),
        ):
            result = await get_controller_devices("omada", "site-1")

        self.assertEqual(result, [])

    async def test_unknown_controller_is_handled(self) -> None:
        with patch(
            "app.api.controllers.controller_service.get_normalized_devices",
            new=AsyncMock(
                side_effect=ControllerNotRegisteredError("unknown")
            ),
        ):
            with self.assertRaises(HTTPException) as context:
                await get_controller_devices("unknown", "site-1")

        self.assertEqual(context.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()
