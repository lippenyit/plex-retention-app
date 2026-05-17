# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Pydantic schemas for run history and run item API endpoints.

from datetime import datetime

from pydantic import BaseModel


class RunItemRead(BaseModel):
    id: int
    run_id: int
    plex_item_id: str
    plex_library_id: str
    title: str
    year: int | None
    file_path: str | None
    file_size_bytes: int
    added_at: datetime | None
    viewed_at: datetime | None
    retention_expires_at: datetime | None
    on_watchlist: bool
    decision: str
    reason: str | None

    model_config = {"from_attributes": True}


class RunRead(BaseModel):
    id: int
    trigger: str
    is_dry_run: bool
    status: str
    started_at: datetime
    finished_at: datetime | None
    scanned_count: int
    candidate_count: int
    actioned_count: int
    skipped_count: int
    error_count: int
    bytes_freed: int
    error_message: str | None

    model_config = {"from_attributes": True}


class RunReadWithItems(RunRead):
    items: list[RunItemRead] = []
