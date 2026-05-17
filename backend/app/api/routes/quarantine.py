# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Quarantine management API routes.
# Lists quarantined items, shows summary stats, and supports manual restoration.

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.routes.auth import require_auth
from backend.app.db.session import get_db
from backend.app.repositories.quarantine_repo import QuarantineRepository
from backend.app.schemas.quarantine import QuarantineItemRead, QuarantineSummary
from backend.app.services.retention_service import RetentionService

logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/api/v1/quarantine", tags=["quarantine"], dependencies=[Depends(require_auth)]
)


@router.get("/summary", response_model=QuarantineSummary)
async def get_summary(db: AsyncSession = Depends(get_db)) -> QuarantineSummary:
    repo = QuarantineRepository(db)
    count, size = await repo.get_summary()
    active = await repo.get_active()
    next_expiry = min((i.expires_at for i in active), default=None)
    return QuarantineSummary(
        active_count=count,
        total_size_bytes=size,
        next_expiry=next_expiry,
    )


@router.get("", response_model=list[QuarantineItemRead])
async def list_quarantine(db: AsyncSession = Depends(get_db)) -> list[QuarantineItemRead]:
    repo = QuarantineRepository(db)
    return await repo.get_active()  # type: ignore[return-value]


@router.post("/{item_id}/restore", status_code=200)
async def restore_item(item_id: int, db: AsyncSession = Depends(get_db)) -> dict:
    """Moves a quarantine item back to its original path."""
    service = RetentionService(db)
    ok = await service.restore_quarantine_item(item_id)
    if not ok:
        raise HTTPException(
            status_code=404,
            detail="Item not found or already deleted/restored",
        )
    return {"ok": True}
