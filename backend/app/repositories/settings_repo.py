# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Repository for AppSettings key-value store database operations.

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.settings import AppSettings


class SettingsRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get(self, key: str) -> str | None:
        result = await self._db.execute(
            select(AppSettings).where(AppSettings.key == key)
        )
        row = result.scalar_one_or_none()
        return row.value if row else None

    async def set(self, key: str, value: str) -> None:
        result = await self._db.execute(
            select(AppSettings).where(AppSettings.key == key)
        )
        row = result.scalar_one_or_none()
        if row:
            row.value = value
        else:
            self._db.add(AppSettings(key=key, value=value))
        await self._db.flush()

    async def get_all(self) -> dict[str, str | None]:
        result = await self._db.execute(select(AppSettings))
        return {row.key: row.value for row in result.scalars().all()}
