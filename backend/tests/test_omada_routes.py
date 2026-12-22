import unittest
from unittest.mock import AsyncMock, patch

from app.api.omada import get_devices, get_sites


class OmadaRouteTests(unittest.IsolatedAsyncioTestCase):
    async def test_existing_sites_route_uses_controller_service(self) -> None:
        response = {"result": [{"siteId": "site-1", "name": "Test"}]}

        with patch(
            "app.api.omada.controller_service.get_sites",
            new=AsyncMock(return_value=response),
        ) as get_sites_mock:
            result = await get_sites()

        self.assertEqual(result, response)
        get_sites_mock.assert_awaited_once_with("omada")

    async def test_existing_devices_route_uses_controller_service(self) -> None:
        response = {
            "result": [{
                "deviceId": "device-1",
                "name": "Test Device",
                "type": "gateway",
            }],
        }

        with patch(
            "app.api.omada.controller_service.get_devices",
            new=AsyncMock(return_value=response),
        ) as get_devices_mock:
            result = await get_devices("site-1")

        self.assertEqual(result[0].id, "device-1")
        self.assertEqual(result[0].site_id, "site-1")
        get_devices_mock.assert_awaited_once_with("omada", "site-1")


if __name__ == "__main__":
    unittest.main()
