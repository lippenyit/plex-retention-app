# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Core retention decision logic.
# Determines whether a Plex movie item is a deletion candidate and why.
# This module is pure business logic with no I/O — it only receives data
# and returns decisions, making it easy to unit-test.

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum

from backend.app.integrations.plex.client import PlexMovieItem
from backend.app.models.exclusion import ExclusionType

logger = logging.getLogger(__name__)


class Decision(str, Enum):
    candidate = "candidate"   # eligible for deletion
    skipped = "skipped"       # not eligible, reason explains why
    protected = "protected"   # manually excluded (never_delete)
    error = "error"           # could not evaluate


@dataclass
class RetentionDecision:
    decision: Decision
    reason: str
    retention_expires_at: datetime | None = None


@dataclass
class LibraryConfig:
    """Flattened retention parameters for a single library evaluation."""
    retention_days: int
    min_age_days: int
    watchlist_protection: bool


def evaluate_item(
    item: PlexMovieItem,
    config: LibraryConfig,
    now: datetime | None = None,
    exclusion_type: ExclusionType | None = None,
) -> RetentionDecision:
    """Evaluates a single Plex movie item against retention rules.

    Returns a RetentionDecision describing whether the item is a candidate
    for deletion and the human-readable reason. Order of checks matches
    the spec so that the most important safety rules are evaluated first.
    """
    if now is None:
        now = datetime.now(tz=timezone.utc)

    # ── Manual exclusions ──────────────────────────────────────────────────────
    if exclusion_type == ExclusionType.never_delete:
        return RetentionDecision(Decision.protected, "Excluded: never delete")

    # delete_next overrides normal skipping rules (admin forced it)
    force_delete = exclusion_type == ExclusionType.delete_next

    # ── Watchlist protection (global safety rule) ──────────────────────────────
    if config.watchlist_protection and item.on_watchlist:
        return RetentionDecision(Decision.skipped, "Skipped: item is on watchlist")

    # ── Must be watched ────────────────────────────────────────────────────────
    if not item.is_watched:
        return RetentionDecision(Decision.skipped, "Skipped: not watched")

    # ── Must have a viewedAt date ──────────────────────────────────────────────
    if item.viewed_at is None:
        return RetentionDecision(Decision.skipped, "Skipped: no viewedAt date")

    # ── Retention period ───────────────────────────────────────────────────────
    expires_at = item.viewed_at + timedelta(days=config.retention_days)
    if not force_delete and now < expires_at:
        days_remaining = (expires_at - now).days
        return RetentionDecision(
            Decision.skipped,
            f"Skipped: watched only {(now - item.viewed_at).days} days ago"
            f" (retention expires in {days_remaining} days)",
            retention_expires_at=expires_at,
        )

    # ── Minimum age since addedAt ──────────────────────────────────────────────
    if not force_delete and config.min_age_days > 0 and item.added_at is not None:
        min_age_expires = item.added_at + timedelta(days=config.min_age_days)
        if now < min_age_expires:
            return RetentionDecision(
                Decision.skipped,
                f"Skipped: added only {(now - item.added_at).days} days ago"
                f" (minimum age not reached)",
            )

    return RetentionDecision(
        Decision.candidate,
        "Candidate: retention period expired",
        retention_expires_at=expires_at,
    )
