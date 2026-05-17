# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Pydantic schemas for global application settings (Plex connection, etc.).

from pydantic import BaseModel


class PlexConnectionSettings(BaseModel):
    plex_url: str
    plex_token: str


class PlexConnectionTestResult(BaseModel):
    ok: bool
    server_name: str | None = None
    error: str | None = None


class DashboardStats(BaseModel):
    plex_connected: bool
    plex_server_name: str | None
    active_library_count: int
    last_run_at: str | None
    next_run_at: str | None
    dry_run_candidate_count: int
    last_errors: list[str]
