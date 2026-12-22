from pydantic import BaseModel


class Client(BaseModel):
    id: str
    name: str
    mac_address: str | None = None
    ip_address: str | None = None
    vendor: str
    connection_type: str | None = None
    status: str = "unknown"
    site_id: str | None = None
    device_id: str | None = None
    ssid: str | None = None
    signal_strength: int | None = None
    uptime: int | None = None
    download_bytes: int | None = None
    upload_bytes: int | None = None
