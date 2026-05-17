# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Repository for Run and RunItem database operations.
# Provides read access to run history and write access during execution.

from sqlalchemy import delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.models.run import Run, RunItem


class RunRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_recent(self, limit: int = 50) -> list[Run]:
        result = await self._db.execute(
            select(Run).order_by(desc(Run.started_at)).limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_id(self, run_id: int) -> Run | None:
        result = await self._db.execute(
            select(Run).where(Run.id == run_id).options(selectinload(Run.items))
        )
        return result.scalar_one_or_none()

    async def get_latest(self) -> Run | None:
        result = await self._db.execute(select(Run).order_by(desc(Run.started_at)).limit(1))
        return result.scalar_one_or_none()

    async def create(self, run: Run) -> Run:
        self._db.add(run)
        await self._db.flush()
        await self._db.refresh(run)
        return run

    async def add_item(self, item: RunItem) -> None:
        self._db.add(item)
        await self._db.flush()

    async def update(self, run: Run) -> Run:
        await self._db.flush()
        await self._db.refresh(run)
        return run

    async def prune_old_runs(self, keep: int = 200) -> None:
        """Deletes all but the most recent `keep` runs. RunItems cascade via FK."""
        recent_ids = select(Run.id).order_by(desc(Run.started_at)).limit(keep).scalar_subquery()
        await self._db.execute(delete(Run).where(Run.id.notin_(recent_ids)))
