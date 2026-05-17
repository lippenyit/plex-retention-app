# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Library ORM model: per-Plex-library retention configuration.
# Each row represents one Plex movie library that the admin has configured.
# Libraries that are not in this table are never touched by the retention engine.

from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.session import Base


class PlexScanMode(str, Enum):
    none = "none"
    scan = "scan"
    scan_and_empty_trash = "scan_and_empty_trash"


class WatchedUserMode(str, Enum):
    owner = "owner"
    specific = "specific"
    any_selected = "any_selected"
    all_selected = "all_selected"


class Library(Base):
    __tablename__ = "libraries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Plex identifiers
    plex_library_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    plex_library_name: Mapped[str] = mapped_column(String(255), nullable=False)
    plex_library_type: Mapped[str] = mapped_column(String(50), nullable=False, default="movie")

    # Retention toggle — disabled by default (safe default)
    retention_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Days to keep a watched movie before it becomes a deletion candidate
    retention_days: Mapped[int] = mapped_column(Integer, nullable=False, default=30)

    # Minimum age (in days since addedAt) before a film can be deleted.
    # Guards against accidental deletion of freshly imported content.
    min_age_days: Mapped[int] = mapped_column(Integer, nullable=False, default=2)

    # Operation modes
    dry_run: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Watchlist protection is a global safety rule — on by default
    watchlist_protection: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Cron expression for scheduled runs (e.g. "0 3 * * *" = daily at 03:00)
    schedule_cron: Mapped[str] = mapped_column(String(100), nullable=False, default="0 3 * * *")

    # Which user's watched state is authoritative
    watched_user_mode: Mapped[str] = mapped_column(
        String(20), nullable=False, default=WatchedUserMode.owner
    )
    # Comma-separated Plex user IDs when mode is specific/any/all
    watched_user_ids: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # What to do in Plex after files are moved/deleted
    plex_scan_mode: Mapped[str] = mapped_column(
        String(30), nullable=False, default=PlexScanMode.scan
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
