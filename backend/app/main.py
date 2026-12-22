
from fastapi import FastAPI

from app.api.controllers import router as controllers_router
from app.api.omada import router as omada_router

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

