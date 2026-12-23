import json
from typing import Any

from app.adapters.base import BaseControllerAdapter
from app.adapters.omada.client import OmadaClient
from app.core.security import decrypt_credentials
from app.models import Controller


class UnsupportedVendorError(ValueError):
    pass


class IncompleteControllerConfigError(ValueError):
    pass


def parse_connection_settings(controller: Controller) -> dict[str, Any]:
    if not controller.connection_settings:
        return {}
    try:
        value = json.loads(controller.connection_settings)
    except json.JSONDecodeError as exc:
        raise IncompleteControllerConfigError(
            "Controller connection settings are invalid."
        ) from exc
    if not isinstance(value, dict):
        raise IncompleteControllerConfigError(
            "Controller connection settings must be a JSON object."
        )
    return value


def build_adapter(controller: Controller) -> BaseControllerAdapter:
    if not controller.enabled:
        raise IncompleteControllerConfigError(
            "Disabled controllers cannot be used."
        )
    if not controller.address.strip():
        raise IncompleteControllerConfigError(
            "Controller address is required."
        )

    if controller.vendor == "omada":
        settings = parse_connection_settings(controller)
        omada_id = settings.get("omada_id")
        if not isinstance(omada_id, str) or not omada_id.strip():
            raise IncompleteControllerConfigError(
                "Omada controller ID is required."
            )
        if not controller.credentials_encrypted:
            raise IncompleteControllerConfigError(
                "Omada API credentials are required."
            )
        try:
            decrypted = decrypt_credentials(controller.credentials_encrypted)
            credentials = json.loads(decrypted)
        except (RuntimeError, json.JSONDecodeError):
            raise IncompleteControllerConfigError(
                "Stored controller credentials are invalid."
            ) from None
        if not isinstance(credentials, dict):
            raise IncompleteControllerConfigError(
                "Stored controller credentials are invalid."
            )
        api_key = credentials.get("api_key")
        if not isinstance(api_key, str) or not api_key.strip():
            raise IncompleteControllerConfigError(
                "Omada API key is required."
            )
        return OmadaClient(
            base_url=controller.address,
            api_key=api_key,
            omada_id=omada_id,
            verify_ssl=controller.verify_ssl,
        )

    raise UnsupportedVendorError(
        f"Live integration is not implemented for vendor '{controller.vendor}'."
    )
