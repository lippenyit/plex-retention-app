# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Pydantic schemas for manual exclusion API endpoints.

from datetime import datetime

from pydantic import BaseModel


class ExclusionCreate(BaseModel):
    plex_item_id: str
    plex_library_id: str
    title: str
    exclusion_type: str  # never_delete | ignore_once | delete_next
    note: str | None = None


class ExclusionRead(BaseModel):
    id: int
    plex_item_id: str
    plex_library_id: str
    title: str
    exclusion_type: str
    note: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
