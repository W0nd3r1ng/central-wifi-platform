
from app.schemas.device import Device
from app.schemas.site import Site
from app.schemas.client import Client


def normalize_mac_address(raw_mac: object) -> str | None:
    if not isinstance(raw_mac, str):
        return None

    mac = raw_mac.strip()
    if not mac:
        return None

    compact = mac.replace("-", "").replace(":", "").replace(".", "")
    if len(compact) != 12:
        return mac

    try:
        bytes.fromhex(compact)
    except ValueError:
        return mac

    return ":".join(
        compact[index:index + 2].upper()
        for index in range(0, 12, 2)
    )


def normalize_client_status(raw_status: object) -> str:
    if not isinstance(raw_status, str):
        return "unknown"

    normalized = raw_status.strip().lower()
    if normalized in {"online", "connected"}:
        return "connected"
    if normalized in {"offline", "disconnected"}:
        return "disconnected"
    return "unknown"


def normalize_connection_type(raw_wireless: object) -> str | None:
    if raw_wireless is True:
        return "wireless"
    if raw_wireless is False:
        return "wired"
    return None


def normalize_client(raw: dict, site_id: str) -> Client:
    mac_address = normalize_mac_address(
        raw.get("mac")
        or raw.get("macAddress")
        or raw.get("clientMac")
    )
    client_id = (
        raw.get("clientId")
        or raw.get("id")
        or mac_address
    )

    if not client_id:
        raise ValueError("Omada client is missing its identifier.")

    name = raw.get("name")
    if not isinstance(name, str) or not name:
        name = mac_address or str(client_id)

    return Client(
        id=str(client_id),
        name=name,
        mac_address=mac_address,
        ip_address=raw.get("ip")
        if isinstance(raw.get("ip"), str)
        else None,
        vendor="omada",
        connection_type=normalize_connection_type(raw.get("wireless")),
        status=normalize_client_status(
            raw.get("authStatus")
            or raw.get("status")
        ),
        site_id=site_id,
        device_id=None,
        ssid=raw.get("ssid")
        if isinstance(raw.get("ssid"), str)
        else None,
        signal_strength=None,
        uptime=None,
        download_bytes=None,
        upload_bytes=None,
    )


def normalize_device_type(raw_type: object) -> str:
    if not isinstance(raw_type, str):
        return "unknown"

    normalized = raw_type.strip().lower().replace("-", "_").replace(" ", "_")
    type_mapping = {
        "ap": "access_point",
        "eap": "access_point",
        "access_point": "access_point",
        "switch": "switch",
        "gateway": "gateway",
        "router": "router",
    }
    return type_mapping.get(normalized, "unknown")


def normalize_device_status(raw_status: object) -> str:
    if not isinstance(raw_status, str):
        return "unknown"

    normalized = raw_status.strip().lower()
    if normalized == "online":
        return "online"
    if normalized == "offline":
        return "offline"
    return "unknown"


def normalize_device(raw: dict, site_id: str) -> Device:
    device_id = raw.get("deviceId") or raw.get("mac")

    if not device_id:
        raise ValueError("Omada device is missing its identifier.")

    return Device(
        id=str(device_id),
        name=raw.get("name") or str(device_id),
        vendor="omada",
        type=normalize_device_type(raw.get("type")),
        model=raw.get("model"),
        ip_address=raw.get("ip"),
        mac_address=raw.get("mac"),
        status=normalize_device_status(raw.get("status")),
        firmware_version=raw.get("firmwareVersion"),
        uptime=raw.get("uptime"),
        site_id=site_id,
    )


def normalize_site(raw: dict, controller_id: str) -> Site:
    site_id = raw.get("siteId")

    if not site_id:
        raise ValueError("Omada site is missing its identifier.")

    return Site(
        id=str(site_id),
        name=raw["name"],
        vendor="omada",
        region=raw.get("region"),
        timezone=raw.get("timeZone"),
        description=raw.get("description"),
        controller_id=controller_id,
    )
