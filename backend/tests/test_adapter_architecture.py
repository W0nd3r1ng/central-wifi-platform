import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from app.adapters.base import BaseControllerAdapter
from app.adapters.omada.client import OmadaClient


class AdapterArchitectureTests(unittest.IsolatedAsyncioTestCase):
    def test_base_adapter_is_abstract(self) -> None:
        self.assertTrue(BaseControllerAdapter.__abstractmethods__)

    def test_omada_client_implements_base_adapter(self) -> None:
        self.assertTrue(issubclass(OmadaClient, BaseControllerAdapter))

    async def test_omada_get_sites_preserves_response_contract(self) -> None:
        response = MagicMock()
        response.raise_for_status = MagicMock()
        response.json = MagicMock(return_value={"result": []})

        http_client = MagicMock()
        http_client.get = AsyncMock(return_value=response)
        http_client.__aenter__ = AsyncMock(return_value=http_client)
        http_client.__aexit__ = AsyncMock(return_value=None)

        with patch(
            "app.adapters.omada.client.httpx.AsyncClient",
            return_value=http_client,
        ):
            result = await OmadaClient().get_sites()

        self.assertEqual(result, {"result": []})

    async def test_omada_get_devices_preserves_response_contract(self) -> None:
        response = MagicMock()
        response.raise_for_status = MagicMock()
        response.json = MagicMock(return_value={"result": []})

        http_client = MagicMock()
        http_client.get = AsyncMock(return_value=response)
        http_client.__aenter__ = AsyncMock(return_value=http_client)
        http_client.__aexit__ = AsyncMock(return_value=None)

        with patch(
            "app.adapters.omada.client.httpx.AsyncClient",
            return_value=http_client,
        ):
            result = await OmadaClient().get_devices("site-1")

        self.assertEqual(result, {"result": []})


if __name__ == "__main__":
    unittest.main()
