# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Library management API routes.
# Handles CRUD for local library retention configs and fetches the
# list of available libraries from Plex.

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.routes.auth import require_auth
from backend.app.db.session import get_db
from backend.app.models.library import Library
from backend.app.repositories.library_repo import LibraryRepository
from backend.app.schemas.library import LibraryCreate, LibraryRead, LibraryUpdate, PlexLibraryInfo
from backend.app.services.plex_service import PlexService
from backend.app.workers.scheduler import sync_library_schedules

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/libraries", tags=["libraries"], dependencies=[Depends(require_auth)])


@router.get("/plex", response_model=list[PlexLibraryInfo])
async def list_plex_libraries(db: AsyncSession = Depends(get_db)) -> list[PlexLibraryInfo]:
    """Returns all libraries from Plex, annotated with local retention status."""
    plex_service = PlexService(db)
    library_repo = LibraryRepository(db)

    plex_libs = await plex_service.list_libraries()
    configured = {lib.plex_library_id: lib for lib in await library_repo.get_all()}

    result = []
    for plib in plex_libs:
        local = configured.get(plib.plex_library_id)
        result.append(
            PlexLibraryInfo(
                plex_library_id=plib.plex_library_id,
                name=plib.name,
                type=plib.type,
                agent=plib.agent,
                item_count=plib.item_count,
                configured=local is not None,
                retention_enabled=local.retention_enabled if local else False,
            )
        )
    return result


@router.get("", response_model=list[LibraryRead])
async def list_libraries(db: AsyncSession = Depends(get_db)) -> list[LibraryRead]:
    """Returns all locally configured library retention settings."""
    repo = LibraryRepository(db)
    return await repo.get_all()  # type: ignore[return-value]


@router.post("", response_model=LibraryRead, status_code=201)
async def create_library(
    body: LibraryCreate, db: AsyncSession = Depends(get_db)
) -> LibraryRead:
    repo = LibraryRepository(db)
    if await repo.get_by_plex_id(body.plex_library_id):
        raise HTTPException(status_code=409, detail="Library already configured")

    library = Library(**body.model_dump())
    library = await repo.create(library)
    await db.commit()
    await sync_library_schedules()
    return library  # type: ignore[return-value]


@router.get("/{library_id}", response_model=LibraryRead)
async def get_library(library_id: int, db: AsyncSession = Depends(get_db)) -> LibraryRead:
    repo = LibraryRepository(db)
    library = await repo.get_by_id(library_id)
    if library is None:
        raise HTTPException(status_code=404, detail="Library not found")
    return library  # type: ignore[return-value]


@router.patch("/{library_id}", response_model=LibraryRead)
async def update_library(
    library_id: int, body: LibraryUpdate, db: AsyncSession = Depends(get_db)
) -> LibraryRead:
    repo = LibraryRepository(db)
    library = await repo.get_by_id(library_id)
    if library is None:
        raise HTTPException(status_code=404, detail="Library not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(library, field, value)

    library = await repo.update(library)
    await db.commit()
    await sync_library_schedules()
    return library  # type: ignore[return-value]


@router.delete("/{library_id}", status_code=204)
async def delete_library(library_id: int, db: AsyncSession = Depends(get_db)) -> None:
    repo = LibraryRepository(db)
    library = await repo.get_by_id(library_id)
    if library is None:
        raise HTTPException(status_code=404, detail="Library not found")
    await repo.delete(library)
    await db.commit()
    await sync_library_schedules()
