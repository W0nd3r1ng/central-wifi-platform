import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from fastapi import HTTPException

from app.adapters.omada.client import OmadaApiError, OmadaClient
from app.adapters.omada.mapper import (
    normalize_client,
    normalize_client_status,
    normalize_connection_type,
    normalize_mac_address,
)
from app.api.controllers import get_controller_clients
from app.core.controller_registry import ControllerNotRegisteredError
from app.schemas.client import Client


class ClientSchemaTests(unittest.TestCase):
    def test_valid_client_data(self) -> None:
        client = Client(
            id="client-1",
            name="Laptop",
            mac_address="AA:BB:CC:DD:EE:FF",
            ip_address="192.168.1.20",
            vendor="omada",
            connection_type="wireless",
            status="connected",
            site_id="site-1",
            ssid="Office",
        )

        self.assertEqual(client.id, "client-1")
        self.assertEqual(client.status, "connected")

    def test_optional_fields_default_to_none(self) -> None:
        client = Client(
            id="client-1",
            name="client-1",
            vendor="omada",
        )

        self.assertIsNone(client.mac_address)
        self.assertIsNone(client.ip_address)
        self.assertIsNone(client.ssid)
        self.assertIsNone(client.uptime)


class OmadaClientMapperTests(unittest.TestCase):
    def test_normalize_verified_common_fields(self) -> None:
        raw = {
            "mac": "AA-BB-CC-DD-EE-FF",
            "name": "Laptop",
            "ip": "192.168.1.20",
            "wireless": True,
            "authStatus": "connected",
            "ssid": "Office",
        }

        client = normalize_client(raw, "site-1")

        self.assertEqual(client.id, "AA:BB:CC:DD:EE:FF")
        self.assertEqual(client.name, "Laptop")
        self.assertEqual(client.mac_address, "AA:BB:CC:DD:EE:FF")
        self.assertEqual(client.ip_address, "192.168.1.20")
        self.assertEqual(client.vendor, "omada")
        self.assertEqual(client.connection_type, "wireless")
        self.assertEqual(client.status, "connected")
        self.assertEqual(client.site_id, "site-1")
        self.assertEqual(client.ssid, "Office")

    def test_missing_optional_values(self) -> None:
        client = normalize_client({"mac": "AA-BB-CC-DD-EE-FF"}, "site-1")

        self.assertIsNone(client.ip_address)
        self.assertIsNone(client.connection_type)
        self.assertIsNone(client.ssid)
        self.assertEqual(client.status, "unknown")

    def test_missing_identifier(self) -> None:
        with self.assertRaises(ValueError):
            normalize_client({"name": "Unknown"}, "site-1")

    def test_mac_address_normalization(self) -> None:
        self.assertEqual(
            normalize_mac_address("aa-bb-cc-dd-ee-ff"),
            "AA:BB:CC:DD:EE:FF",
        )

    def test_unknown_status_and_connection_values(self) -> None:
        self.assertEqual(normalize_client_status("blocked"), "unknown")
        self.assertEqual(normalize_client_status(1), "unknown")
        self.assertIsNone(normalize_connection_type("wireless"))


class OmadaClientAdapterTests(unittest.IsolatedAsyncioTestCase):
    async def test_correct_endpoint_and_pagination(self) -> None:
        response = MagicMock()
        response.raise_for_status = MagicMock()
        response.json = MagicMock(return_value={
            "errorCode": 0,
            "msg": "Success.",
            "result": {
                "data": [],
                "totalRows": 0,
                "currentPage": 1,
                "currentSize": 100,
            },
        })

        http_client = MagicMock()
        http_client.get = AsyncMock(return_value=response)
        http_client.__aenter__ = AsyncMock(return_value=http_client)
        http_client.__aexit__ = AsyncMock(return_value=None)

        with patch(
            "app.adapters.omada.client.httpx.AsyncClient",
            return_value=http_client,
        ):
            result = await OmadaClient().get_clients("site-1")

        self.assertEqual(result["result"], [])
        called_url = http_client.get.await_args.args[0]
        self.assertIn("/openapi/v1/", called_url)
        self.assertIn("/sites/site-1/clients", called_url)
        self.assertIn("currentPage=1", called_url)
        self.assertIn("pageSize=100", called_url)

    async def test_api_level_error_is_not_swallowed(self) -> None:
        response = MagicMock()
        response.raise_for_status = MagicMock()
        response.json = MagicMock(return_value={
            "errorCode": -1,
            "msg": "Permission denied.",
            "result": None,
        })

        http_client = MagicMock()
        http_client.get = AsyncMock(return_value=response)
        http_client.__aenter__ = AsyncMock(return_value=http_client)
        http_client.__aexit__ = AsyncMock(return_value=None)

        with patch(
            "app.adapters.omada.client.httpx.AsyncClient",
            return_value=http_client,
        ):
            with self.assertRaises(OmadaApiError):
                await OmadaClient().get_clients("site-1")

    async def test_malformed_response_is_rejected(self) -> None:
        response = MagicMock()
        response.raise_for_status = MagicMock()
        response.json = MagicMock(return_value={"errorCode": 0, "result": []})

        http_client = MagicMock()
        http_client.get = AsyncMock(return_value=response)
        http_client.__aenter__ = AsyncMock(return_value=http_client)
        http_client.__aexit__ = AsyncMock(return_value=None)

        with patch(
            "app.adapters.omada.client.httpx.AsyncClient",
            return_value=http_client,
        ):
            with self.assertRaises(ValueError):
                await OmadaClient().get_clients("site-1")


class UnifiedClientRouteTests(unittest.IsolatedAsyncioTestCase):
    async def test_successful_client_endpoint(self) -> None:
        clients = [
            Client(
                id="AA:BB:CC:DD:EE:FF",
                name="Laptop",
                vendor="omada",
                site_id="site-1",
            )
        ]

        with patch(
            "app.api.controllers.controller_service.get_normalized_clients",
            new=AsyncMock(return_value=clients),
        ) as get_clients_mock:
            result = await get_controller_clients("omada", "site-1")

        self.assertEqual(result, clients)
        get_clients_mock.assert_awaited_once_with("omada", "site-1")

    async def test_empty_client_list(self) -> None:
        with patch(
            "app.api.controllers.controller_service.get_normalized_clients",
            new=AsyncMock(return_value=[]),
        ):
            result = await get_controller_clients("omada", "site-1")

        self.assertEqual(result, [])

    async def test_unknown_controller_returns_404(self) -> None:
        with patch(
            "app.api.controllers.controller_service.get_normalized_clients",
            new=AsyncMock(
                side_effect=ControllerNotRegisteredError("unknown")
            ),
        ):
            with self.assertRaises(HTTPException) as context:
                await get_controller_clients("unknown", "site-1")

        self.assertEqual(context.exception.status_code, 404)

    async def test_upstream_api_error_returns_502(self) -> None:
        with patch(
            "app.api.controllers.controller_service.get_normalized_clients",
            new=AsyncMock(side_effect=OmadaApiError("upstream error")),
        ):
            with self.assertRaises(HTTPException) as context:
                await get_controller_clients("omada", "site-1")

        self.assertEqual(context.exception.status_code, 502)


if __name__ == "__main__":
    unittest.main()
