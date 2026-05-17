# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Pydantic schemas for library API endpoints.
# Separates API contract from ORM models.

from datetime import datetime

from pydantic import BaseModel, Field


class LibraryBase(BaseModel):
    retention_enabled: bool = False
    retention_days: int = Field(default=30, ge=0, le=3650)
    min_age_days: int = Field(default=2, ge=0)
    dry_run: bool = True
    watchlist_protection: bool = True
    schedule_cron: str = "0 3 * * *"
    watched_user_mode: str = "owner"
    watched_user_ids: str | None = None
    plex_scan_mode: str = "scan"


class LibraryCreate(LibraryBase):
    plex_library_id: str
    plex_library_name: str
    plex_library_type: str = "movie"


class LibraryUpdate(LibraryBase):
    pass


class LibraryRead(LibraryBase):
    id: int
    plex_library_id: str
    plex_library_name: str
    plex_library_type: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PlexLibraryInfo(BaseModel):
    """Raw library info returned by the Plex API, before it is saved locally."""
    plex_library_id: str
    name: str
    type: str
    agent: str
    item_count: int
    # Whether this library already has a local retention config
    configured: bool = False
    retention_enabled: bool = False
