# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Application settings API routes.
# Handles Plex connection configuration and the dashboard summary.

import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.routes.auth import require_auth
from backend.app.db.session import get_db
from backend.app.repositories.library_repo import LibraryRepository
from backend.app.repositories.run_repo import RunRepository
from backend.app.schemas.settings import (
    DashboardStats,
    PlexConnectionSettings,
    PlexConnectionTestResult,
)
from backend.app.services.plex_service import PlexService
from backend.app.workers.scheduler import scheduler

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/settings", tags=["settings"], dependencies=[Depends(require_auth)])


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard(db: AsyncSession = Depends(get_db)) -> DashboardStats:
    plex_service = PlexService(db)
    library_repo = LibraryRepository(db)
    run_repo = RunRepository(db)

    plex_ok, plex_name = await plex_service.get_connection_status()
    active_libs = await library_repo.get_active()
    latest_run = await run_repo.get_latest()

    dry_run_candidates = latest_run.candidate_count if latest_run else 0

    # Determine next run from scheduler
    next_run_at = None
    for job in scheduler.get_jobs():
        if job.id.startswith("retention_library_") and job.next_run_time:
            ts = job.next_run_time.isoformat()
            if next_run_at is None or ts < next_run_at:
                next_run_at = ts

    last_errors: list[str] = []
    if latest_run and latest_run.error_message:
        last_errors.append(latest_run.error_message)

    return DashboardStats(
        plex_connected=plex_ok,
        plex_server_name=plex_name,
        active_library_count=len(active_libs),
        last_run_at=latest_run.started_at.isoformat() if latest_run else None,
        next_run_at=next_run_at,
        dry_run_candidate_count=dry_run_candidates,
        last_errors=last_errors,
    )


@router.get("/plex", response_model=PlexConnectionSettings)
async def get_plex_settings(db: AsyncSession = Depends(get_db)) -> PlexConnectionSettings:
    from backend.app.config import settings as app_settings
    from backend.app.repositories.settings_repo import SettingsRepository

    repo = SettingsRepository(db)
    url = await repo.get("plex_url") or app_settings.plex_url
    # Never return the token — return masked version for UI display
    token = await repo.get("plex_token") or app_settings.plex_token
    masked = ("*" * (len(token) - 4) + token[-4:]) if len(token) > 4 else "****"
    return PlexConnectionSettings(plex_url=url, plex_token=masked)


@router.post("/plex/test", response_model=PlexConnectionTestResult)
async def test_plex_connection(
    body: PlexConnectionSettings, db: AsyncSession = Depends(get_db)
) -> PlexConnectionTestResult:
    plex_service = PlexService(db)
    ok, name, error = await plex_service.test_connection(body.plex_url, body.plex_token)
    return PlexConnectionTestResult(ok=ok, server_name=name, error=error)


@router.post("/plex", response_model=PlexConnectionTestResult)
async def save_plex_settings(
    body: PlexConnectionSettings, db: AsyncSession = Depends(get_db)
) -> PlexConnectionTestResult:
    plex_service = PlexService(db)
    ok, name, error = await plex_service.test_connection(body.plex_url, body.plex_token)
    if ok:
        await plex_service.save_connection(body.plex_url, body.plex_token)
    return PlexConnectionTestResult(ok=ok, server_name=name, error=error)
