# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# RetentionService: orchestrates one full retention scan for all active libraries.
# Coordinates Plex data fetching, retention decision evaluation, Plex API deletion,
# and database recording of the run.
#
# Files are deleted via the Plex API (DELETE /library/metadata/{ratingKey}),
# which causes Plex to remove both its metadata and the physical files.
# This requires "Allow media deletion" to be enabled in Plex server settings.

import logging
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.retention import Decision, LibraryConfig, evaluate_item
from backend.app.models.exclusion import ExclusionType
from backend.app.models.library import Library, PlexScanMode
from backend.app.models.run import ItemDecision, Run, RunItem, RunStatus, RunTrigger
from backend.app.repositories.exclusion_repo import ExclusionRepository
from backend.app.repositories.library_repo import LibraryRepository
from backend.app.repositories.run_repo import RunRepository
from backend.app.services.plex_service import PlexService

logger = logging.getLogger(__name__)


class RetentionService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._library_repo = LibraryRepository(db)
        self._run_repo = RunRepository(db)
        self._exclusion_repo = ExclusionRepository(db)
        self._plex_service = PlexService(db)

    async def run_all_libraries(
        self,
        is_dry_run: bool,
        trigger: str = RunTrigger.scheduled,
    ) -> Run:
        """Runs retention for all enabled libraries.

        When is_dry_run=True no files are touched; decisions are recorded but
        Plex API delete calls are skipped.
        """
        now = datetime.now(tz=timezone.utc)
        run = Run(
            trigger=trigger,
            is_dry_run=is_dry_run,
            status=RunStatus.running,
        )
        run = await self._run_repo.create(run)

        libraries = await self._library_repo.get_active()
        if not libraries:
            logger.info("No active retention libraries — nothing to do")
            run.status = RunStatus.completed
            run.finished_at = datetime.now(tz=timezone.utc)
            await self._run_repo.update(run)
            return run

        try:
            for library in libraries:
                await self._process_library(library, run, is_dry_run, now)
            run.status = RunStatus.completed
        except Exception as exc:
            logger.error("Retention run failed: %s", exc, exc_info=True)
            run.status = RunStatus.failed
            run.error_message = str(exc)

        run.finished_at = datetime.now(tz=timezone.utc)
        await self._run_repo.update(run)
        await self._run_repo.prune_old_runs(keep=200)
        return run

    async def _process_library(
        self, library: Library, run: Run, is_dry_run: bool, now: datetime
    ) -> None:
        logger.info(
            "Processing library %s (%s) | dry_run=%s",
            library.plex_library_name,
            library.plex_library_id,
            is_dry_run,
        )

        config = LibraryConfig(
            retention_days=library.retention_days,
            min_age_days=library.min_age_days,
            watchlist_protection=library.watchlist_protection,
        )

        items = await self._plex_service.get_library_items(
            library.plex_library_id, watched_only=True
        )
        run.scanned_count += len(items)

        actioned_this_library = False

        for item in items:
            exclusion = await self._exclusion_repo.get_by_plex_id(item.plex_item_id)
            exclusion_type = ExclusionType(exclusion.exclusion_type) if exclusion else None

            result = evaluate_item(item, config, now=now, exclusion_type=exclusion_type)

            db_item = RunItem(
                run_id=run.id,
                plex_item_id=item.plex_item_id,
                plex_library_id=library.plex_library_id,
                title=item.title,
                year=item.year,
                file_path=item.file_paths[0] if item.file_paths else None,
                file_size_bytes=item.file_size_bytes,
                added_at=item.added_at,
                viewed_at=item.viewed_at,
                retention_expires_at=result.retention_expires_at,
                on_watchlist=item.on_watchlist,
                decision=ItemDecision.skipped,
                reason=result.reason,
            )

            if result.decision == Decision.candidate:
                run.candidate_count += 1

                if is_dry_run or library.dry_run:
                    db_item.decision = ItemDecision.skipped
                    db_item.reason = f"[dry-run] {result.reason}"
                else:
                    db_item = await self._delete_via_plex(item, db_item, run)
                    if db_item.decision == ItemDecision.deleted:
                        actioned_this_library = True
                        # Remove ignore_once exclusion after actioning
                        if exclusion_type == ExclusionType.ignore_once and exclusion:
                            await self._exclusion_repo.delete(exclusion)
            elif result.decision == Decision.protected:
                db_item.decision = ItemDecision.skipped
                run.skipped_count += 1
            else:
                db_item.decision = ItemDecision.skipped
                run.skipped_count += 1

            await self._run_repo.add_item(db_item)

        if actioned_this_library and not is_dry_run and not library.dry_run:
            await self._post_process_library(library)

    async def _delete_via_plex(self, item, db_item: RunItem, run: Run) -> RunItem:
        """Deletes a media item via the Plex API."""
        try:
            success = await self._plex_service.delete_item(item.plex_item_id)
            if success:
                db_item.decision = ItemDecision.deleted
                db_item.reason = "Deleted via Plex API"
                run.actioned_count += 1
                run.bytes_freed += item.file_size_bytes
                logger.info("Deleted '%s' via Plex API (id=%s)", item.title, item.plex_item_id)
            else:
                db_item.decision = ItemDecision.error
                db_item.reason = "Plex API delete returned error"
                run.error_count += 1
        except Exception as exc:
            logger.error("Failed to delete '%s' via Plex API: %s", item.title, exc)
            db_item.decision = ItemDecision.error
            db_item.reason = str(exc)
            run.error_count += 1
        return db_item

    async def _post_process_library(self, library: Library) -> None:
        mode = library.plex_scan_mode
        if mode in (PlexScanMode.scan, PlexScanMode.scan_and_empty_trash):
            logger.info("Triggering Plex scan for library %s", library.plex_library_id)
            await self._plex_service.trigger_library_scan(library.plex_library_id)
        if mode == PlexScanMode.scan_and_empty_trash:
            logger.info("Emptying Plex trash for library %s", library.plex_library_id)
            await self._plex_service.empty_trash(library.plex_library_id)
