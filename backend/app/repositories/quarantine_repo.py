# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Repository for QuarantineItem database operations.

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.quarantine import QuarantineItem


class QuarantineRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_active(self) -> list[QuarantineItem]:
        """Returns items in quarantine that have not been permanently deleted or restored."""
        result = await self._db.execute(
            select(QuarantineItem)
            .where(
                QuarantineItem.permanently_deleted.is_(False),
                QuarantineItem.restored.is_(False),
            )
            .order_by(QuarantineItem.expires_at)
        )
        return list(result.scalars().all())

    async def get_expired(self, now: datetime) -> list[QuarantineItem]:
        """Returns active quarantine items whose expiry has passed."""
        result = await self._db.execute(
            select(QuarantineItem)
            .where(
                QuarantineItem.permanently_deleted.is_(False),
                QuarantineItem.restored.is_(False),
                QuarantineItem.expires_at <= now,
            )
        )
        return list(result.scalars().all())

    async def get_by_id(self, item_id: int) -> QuarantineItem | None:
        result = await self._db.execute(
            select(QuarantineItem).where(QuarantineItem.id == item_id)
        )
        return result.scalar_one_or_none()

    async def get_summary(self) -> tuple[int, int]:
        """Returns (active_count, total_size_bytes) for active quarantine items."""
        result = await self._db.execute(
            select(func.count(), func.coalesce(func.sum(QuarantineItem.file_size_bytes), 0))
            .where(
                QuarantineItem.permanently_deleted.is_(False),
                QuarantineItem.restored.is_(False),
            )
        )
        row = result.one()
        return int(row[0]), int(row[1])

    async def create(self, item: QuarantineItem) -> QuarantineItem:
        self._db.add(item)
        await self._db.flush()
        await self._db.refresh(item)
        return item

    async def update(self, item: QuarantineItem) -> QuarantineItem:
        await self._db.flush()
        await self._db.refresh(item)
        return item
