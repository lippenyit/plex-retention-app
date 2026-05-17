# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Run history and manual trigger API routes.
# Provides "Scan now", "Dry-run now", and "Apply retention now" functionality.

import logging

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.routes.auth import require_auth
from backend.app.db.session import get_db
from backend.app.models.run import RunTrigger
from backend.app.repositories.run_repo import RunRepository
from backend.app.schemas.run import RunRead, RunReadWithItems
from backend.app.services.retention_service import RetentionService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/runs", tags=["runs"], dependencies=[Depends(require_auth)])


@router.get("", response_model=list[RunRead])
async def list_runs(
    limit: int = 50, db: AsyncSession = Depends(get_db)
) -> list[RunRead]:
    repo = RunRepository(db)
    return await repo.get_recent(limit=limit)  # type: ignore[return-value]


@router.get("/{run_id}", response_model=RunReadWithItems)
async def get_run(run_id: int, db: AsyncSession = Depends(get_db)) -> RunReadWithItems:
    repo = RunRepository(db)
    run = await repo.get_by_id(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return run  # type: ignore[return-value]


@router.post("/dry-run", response_model=RunRead, status_code=202)
async def trigger_dry_run(
    background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)
) -> RunRead:
    """Schedules a dry-run immediately in the background."""
    service = RetentionService(db)
    run = await service.run_all_libraries(
        is_dry_run=True, trigger=RunTrigger.dry_run_manual
    )
    return run  # type: ignore[return-value]


@router.post("/apply", response_model=RunRead, status_code=202)
async def trigger_apply(
    background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)
) -> RunRead:
    """Triggers a real retention run (respects per-library dry_run setting)."""
    service = RetentionService(db)
    run = await service.run_all_libraries(
        is_dry_run=False, trigger=RunTrigger.manual
    )
    return run  # type: ignore[return-value]
