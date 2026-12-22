from pydantic import BaseModel


class Site(BaseModel):
    id: str
    name: str
    vendor: str
    region: str | None = None
    timezone: str | None = None
    description: str | None = None
    controller_id: str | None = None
