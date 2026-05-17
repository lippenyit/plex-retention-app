# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# APScheduler-based job scheduler for the retention engine.
# Loads active library schedules from the database on startup and
# re-syncs them whenever library settings change.
# Also schedules the daily quarantine purge job.

import logging
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from backend.app.db.session import AsyncSessionLocal

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def _run_retention(is_dry_run: bool = False) -> None:
    """Job target: creates a DB session and runs all active libraries."""
    from backend.app.models.run import RunTrigger
    from backend.app.services.retention_service import RetentionService

    async with AsyncSessionLocal() as db:
        service = RetentionService(db)
        try:
            run = await service.run_all_libraries(
                is_dry_run=is_dry_run,
                trigger=RunTrigger.scheduled,
            )
            await db.commit()
            logger.info("Scheduled retention run #%d completed: %s", run.id, run.status)
        except Exception as exc:
            await db.rollback()
            logger.error("Scheduled retention run failed: %s", exc, exc_info=True)


async def sync_library_schedules() -> None:
    """Reads active libraries from DB and registers/updates their cron jobs."""
    from backend.app.repositories.library_repo import LibraryRepository

    async with AsyncSessionLocal() as db:
        repo = LibraryRepository(db)
        libraries = await repo.get_active()

    # Remove all existing library jobs to re-register cleanly
    for job in scheduler.get_jobs():
        if job.id.startswith("retention_library_"):
            job.remove()

    for library in libraries:
        job_id = f"retention_library_{library.plex_library_id}"
        try:
            scheduler.add_job(
                _run_retention,
                trigger=CronTrigger.from_crontab(library.schedule_cron),
                id=job_id,
                name=f"Retention: {library.plex_library_name}",
                replace_existing=True,
                kwargs={"is_dry_run": library.dry_run},
                misfire_grace_time=300,
            )
            logger.info(
                "Scheduled retention for library %s: %s",
                library.plex_library_name,
                library.schedule_cron,
            )
        except Exception as exc:
            logger.error(
                "Failed to schedule library %s: %s", library.plex_library_name, exc
            )



def start_scheduler() -> None:
    if not scheduler.running:
        scheduler.start()
        logger.info("Scheduler started")


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")
