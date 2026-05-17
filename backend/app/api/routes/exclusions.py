# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Manual exclusion API routes.
# Allows admins to mark individual movies as never_delete, ignore_once,
# or delete_next.

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.routes.auth import require_auth
from backend.app.db.session import get_db
from backend.app.models.exclusion import Exclusion
from backend.app.repositories.exclusion_repo import ExclusionRepository
from backend.app.schemas.exclusion import ExclusionCreate, ExclusionRead

logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/api/v1/exclusions", tags=["exclusions"], dependencies=[Depends(require_auth)]
)

VALID_TYPES = {"never_delete", "ignore_once", "delete_next"}


@router.get("", response_model=list[ExclusionRead])
async def list_exclusions(db: AsyncSession = Depends(get_db)) -> list[ExclusionRead]:
    repo = ExclusionRepository(db)
    return await repo.get_all()  # type: ignore[return-value]


@router.post("", response_model=ExclusionRead, status_code=201)
async def upsert_exclusion(
    body: ExclusionCreate, db: AsyncSession = Depends(get_db)
) -> ExclusionRead:
    if body.exclusion_type not in VALID_TYPES:
        raise HTTPException(
            status_code=422,
            detail=f"exclusion_type must be one of {sorted(VALID_TYPES)}",
        )
    repo = ExclusionRepository(db)
    exclusion = Exclusion(**body.model_dump())
    return await repo.upsert(exclusion)  # type: ignore[return-value]


@router.delete("/{plex_item_id}", status_code=204)
async def delete_exclusion(plex_item_id: str, db: AsyncSession = Depends(get_db)) -> None:
    repo = ExclusionRepository(db)
    deleted = await repo.delete_by_plex_id(plex_item_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Exclusion not found")
