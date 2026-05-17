# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Repository for Exclusion (manual per-movie overrides) database operations.

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.exclusion import Exclusion


class ExclusionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_all(self) -> list[Exclusion]:
        result = await self._db.execute(select(Exclusion).order_by(Exclusion.title))
        return list(result.scalars().all())

    async def get_by_plex_id(self, plex_item_id: str) -> Exclusion | None:
        result = await self._db.execute(
            select(Exclusion).where(Exclusion.plex_item_id == plex_item_id)
        )
        return result.scalar_one_or_none()

    async def upsert(self, exclusion: Exclusion) -> Exclusion:
        existing = await self.get_by_plex_id(exclusion.plex_item_id)
        if existing:
            existing.exclusion_type = exclusion.exclusion_type
            existing.note = exclusion.note
            await self._db.flush()
            await self._db.refresh(existing)
            return existing
        self._db.add(exclusion)
        await self._db.flush()
        await self._db.refresh(exclusion)
        return exclusion

    async def delete(self, exclusion: Exclusion) -> None:
        await self._db.delete(exclusion)
        await self._db.flush()

    async def delete_by_plex_id(self, plex_item_id: str) -> bool:
        exclusion = await self.get_by_plex_id(plex_item_id)
        if exclusion:
            await self.delete(exclusion)
            return True
        return False
