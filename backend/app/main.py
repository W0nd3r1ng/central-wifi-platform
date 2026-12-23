
from fastapi import FastAPI
from sqlalchemy import select

from app.api.controllers import router as controllers_router
from app.api.omada import router as omada_router
from app.api.auth import router as auth_router
from app.api.platform import router as platform_router
from app.api.monitoring import router as monitoring_router
from app.api.wireless import router as wireless_router
from app.core.database import Base, engine, SessionLocal
from app.core.config import settings
from app.core.security import hash_password
from app.models import Organization, Role, User

app = FastAPI(
    title="Central WiFi Management Platform",
    description="Unified multi-vendor WiFi management API",
    version="0.1.0"
)


@app.get("/")
async def root():
    return {
        "message": "Central WiFi Management Platform API",
        "status": "running"
    }


@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "service": "central-wifi-backend"
    }


app.include_router(omada_router)
app.include_router(controllers_router)
app.include_router(auth_router)
app.include_router(platform_router)
app.include_router(monitoring_router)
app.include_router(wireless_router)


@app.on_event("startup")
def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)
    if settings.BOOTSTRAP_ADMIN_EMAIL and settings.BOOTSTRAP_ADMIN_PASSWORD:
        with SessionLocal() as db:
            if not db.scalar(select(User).where(User.email == settings.BOOTSTRAP_ADMIN_EMAIL.lower())):
                organization = db.scalar(select(Organization).where(Organization.slug == "platform"))
                if not organization:
                    organization = Organization(name="Platform", slug="platform")
                    db.add(organization)
                    db.flush()
                db.add(User(
                    email=settings.BOOTSTRAP_ADMIN_EMAIL.lower(),
                    name="Platform Administrator",
                    password_hash=hash_password(settings.BOOTSTRAP_ADMIN_PASSWORD),
                    role=Role.PLATFORM_ADMIN.value,
                    organization_id=organization.id,
                ))
                db.commit()

