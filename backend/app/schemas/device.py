
from pydantic import BaseModel
from typing import Literal


class Device(BaseModel):
    id: str
    name: str
    vendor: Literal["omada", "unifi", "mikrotik", "openwrt"]
    type: str
    model: str | None = None
    ip_address: str | None = None
    mac_address: str | None = None
    status: str = "unknown"
    firmware_version: str | None = None
    uptime: int | None = None
    site_id: str | None = None
