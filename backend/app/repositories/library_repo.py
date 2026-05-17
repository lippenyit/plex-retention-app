# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Repository for Library database operations.
# Encapsulates all SQL queries for the libraries table.

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.library import Library


class LibraryRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_all(self) -> list[Library]:
        result = await self._db.execute(select(Library).order_by(Library.plex_library_name))
        return list(result.scalars().all())

    async def get_by_plex_id(self, plex_library_id: str) -> Library | None:
        result = await self._db.execute(
            select(Library).where(Library.plex_library_id == plex_library_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, library_id: int) -> Library | None:
        result = await self._db.execute(select(Library).where(Library.id == library_id))
        return result.scalar_one_or_none()

    async def get_active(self) -> list[Library]:
        result = await self._db.execute(
            select(Library).where(Library.retention_enabled.is_(True))
        )
        return list(result.scalars().all())

    async def create(self, library: Library) -> Library:
        self._db.add(library)
        await self._db.flush()
        await self._db.refresh(library)
        return library

    async def update(self, library: Library) -> Library:
        await self._db.flush()
        await self._db.refresh(library)
        return library

    async def delete(self, library: Library) -> None:
        await self._db.delete(library)
        await self._db.flush()
