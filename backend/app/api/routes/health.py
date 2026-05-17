# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Health and version endpoints.
# /health is used by Docker healthcheck and orchestrators.
# /version exposes the application version for dashboard display.

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

APP_VERSION = "0.1.0"


class HealthResponse(BaseModel):
    status: str


class VersionResponse(BaseModel):
    version: str


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/version", response_model=VersionResponse, tags=["system"])
async def version() -> VersionResponse:
    return VersionResponse(version=APP_VERSION)
