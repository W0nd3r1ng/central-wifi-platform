from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    slug: str = Field(pattern=r"^[a-z0-9-]+$", min_length=1, max_length=100)


class OrganizationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str
    enabled: bool


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: str
    name: str
    password: str = Field(min_length=8)
    role: str
    organization_id: int | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    name: str
    role: str
    enabled: bool
    organization_id: int | None


class ControllerCreate(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=255)
    vendor: str
    address: str
    organization_id: int
    enabled: bool = True
    verify_ssl: bool = False
    credentials: dict[str, str] | None = None
    connection_settings: dict[str, object] | None = None


class ControllerUpdate(BaseModel):
    name: str | None = None
    address: str | None = None
    enabled: bool | None = None
    verify_ssl: bool | None = None
    credentials: dict[str, str] | None = None
    connection_settings: dict[str, object] | None = None


class ControllerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    organization_id: int
    name: str
    vendor: str
    address: str
    enabled: bool
    verify_ssl: bool
    status: str
    last_successful_communication: datetime | None
    last_error: str | None
