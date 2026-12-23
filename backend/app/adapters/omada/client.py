
from typing import Any

import httpx

from app.adapters.base import BaseControllerAdapter
from app.adapters.omada.mapper import (
    normalize_client,
    normalize_device,
    normalize_site,
)
from app.core.config import settings
from app.schemas.client import Client
from app.schemas.device import Device
from app.schemas.site import Site


class OmadaApiError(RuntimeError):
    pass


class OmadaClient(BaseControllerAdapter):
    vendor = "omada"
    capabilities = {
        "health": True,
        "sites": True,
        "devices": True,
        "clients": True,
        "wireless": False,
        "configuration": False,
    }

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        omada_id: str | None = None,
        verify_ssl: bool | None = None,
    ) -> None:
        self.base_url = (base_url or settings.OMADA_BASE_URL).rstrip("/")
        self.omada_id = omada_id or settings.OMADA_ID
        self.api_key = api_key or settings.OMADA_API_KEY
        self.verify_ssl = (
            verify_ssl if verify_ssl is not None else settings.OMADA_VERIFY_SSL
        )

    async def check_health(self) -> dict[str, Any]:
        try:
            await self.get_sites()
            return {"available": True, "status": "healthy", "error": None}
        except Exception:
            return {
                "available": False,
                "status": "unavailable",
                "error": "Controller health check failed.",
            }

    async def get_sites(self) -> dict[str, Any]:
        url = f"{self.base_url}/openapi/v1/{self.omada_id}/sites"

        async with httpx.AsyncClient(
            verify=self.verify_ssl,
            timeout=15.0
        ) as client:
            response = await client.get(
                url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Accept": "application/json"
                }
            )

            response.raise_for_status()
            return response.json()

    async def get_devices(self, site_id: str) -> dict[str, Any]:
        url = (
            f"{self.base_url}/openapi/v1/{self.omada_id}"
            f"/sites/{site_id}/devices/all"
        )

        async with httpx.AsyncClient(
            verify=self.verify_ssl,
            timeout=15.0
        ) as client:
            response = await client.get(
                url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Accept": "application/json"
                }
            )

            response.raise_for_status()
            return response.json()

    def normalize_sites(
        self,
        raw: dict[str, Any],
        controller_id: str,
    ) -> list[Site]:
        result = raw.get("result", {})
        if not isinstance(result, dict):
            return []

        data = result.get("data", [])
        if not isinstance(data, list):
            return []

        return [
            normalize_site(site, controller_id)
            for site in data
            if isinstance(site, dict)
        ]

    def normalize_devices(
        self,
        raw: dict[str, Any],
        site_id: str,
    ) -> list[Device]:
        data = raw.get("result", [])

        if not isinstance(data, list):
            return []

        return [
            normalize_device(device, site_id)
            for device in data
            if isinstance(device, dict)
        ]

    async def get_clients(self, site_id: str) -> dict[str, Any]:
        page = 1
        page_size = 100
        combined: list[dict[str, Any]] = []

        async with httpx.AsyncClient(
            verify=self.verify_ssl,
            timeout=15.0,
        ) as client:
            while True:
                url = (
                    f"{self.base_url}/openapi/v1/{self.omada_id}"
                    f"/sites/{site_id}/clients"
                    f"?currentPage={page}&pageSize={page_size}"
                )
                response = await client.get(
                    url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Accept": "application/json",
                    },
                )
                response.raise_for_status()

                payload = response.json()
                if not isinstance(payload, dict):
                    raise ValueError("Malformed Omada client response.")

                error_code = payload.get("errorCode")
                if error_code != 0:
                    raise OmadaApiError(
                        "Omada Controller rejected the client request."
                    )

                result = payload.get("result")
                if not isinstance(result, dict):
                    raise ValueError("Malformed Omada client response.")

                data = result.get("data", [])
                if not isinstance(data, list):
                    raise ValueError("Malformed Omada client response.")

                combined.extend(
                    item for item in data
                    if isinstance(item, dict)
                )

                total_rows = result.get("totalRows")
                if not isinstance(total_rows, int) or total_rows <= 0:
                    break

                if len(combined) >= total_rows:
                    break

                result_page = result.get("currentPage")
                next_page = (
                    result_page + 1
                    if isinstance(result_page, int)
                    else page + 1
                )

                if not data or next_page <= page:
                    break

                page = next_page

        return {"errorCode": 0, "msg": "Success.", "result": combined}

    def normalize_clients(
        self,
        raw: dict[str, Any],
        site_id: str,
    ) -> list[Client]:
        result = raw.get("result")
        if not isinstance(result, list):
            return []

        return [
            normalize_client(client, site_id)
            for client in result
            if isinstance(client, dict)
        ]
