# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Pydantic schemas for quarantine management API endpoints.

from datetime import datetime

from pydantic import BaseModel


class QuarantineItemRead(BaseModel):
    id: int
    plex_item_id: str
    plex_library_id: str
    title: str
    year: int | None
    original_path: str
    quarantine_path: str
    file_size_bytes: int
    quarantined_at: datetime
    expires_at: datetime
    permanently_deleted: bool
    deleted_at: datetime | None
    restored: bool
    restored_at: datetime | None

    model_config = {"from_attributes": True}


class QuarantineSummary(BaseModel):
    active_count: int
    total_size_bytes: int
    next_expiry: datetime | None
