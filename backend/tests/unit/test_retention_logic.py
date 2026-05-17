# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Unit tests for the core retention decision logic.
# These tests are pure logic tests — no database, no filesystem, no HTTP.

from datetime import datetime, timedelta, timezone

import pytest

from backend.app.core.retention import Decision, LibraryConfig, evaluate_item
from backend.app.integrations.plex.client import PlexMovieItem
from backend.app.models.exclusion import ExclusionType

NOW = datetime(2026, 5, 17, 12, 0, 0, tzinfo=timezone.utc)

BASE_CONFIG = LibraryConfig(
    retention_days=30,
    min_age_days=2,
    watchlist_protection=True,
)

BASE_ITEM = PlexMovieItem(
    plex_item_id="100",
    title="Test Movie",
    year=2024,
    file_paths=["/media/movies/Test Movie (2024)/movie.mkv"],
    file_size_bytes=5_000_000_000,
    added_at=NOW - timedelta(days=60),
    viewed_at=NOW - timedelta(days=35),
    is_watched=True,
    on_watchlist=False,
)


def test_candidate_when_all_conditions_met():
    result = evaluate_item(BASE_ITEM, BASE_CONFIG, now=NOW)
    assert result.decision == Decision.candidate


def test_skipped_when_not_watched():
    item = BASE_ITEM.__class__(
        **{**BASE_ITEM.__dict__, "is_watched": False, "viewed_at": None}
    )
    result = evaluate_item(item, BASE_CONFIG, now=NOW)
    assert result.decision == Decision.skipped
    assert "not watched" in result.reason


def test_skipped_when_on_watchlist():
    item = BASE_ITEM.__class__(**{**BASE_ITEM.__dict__, "on_watchlist": True})
    result = evaluate_item(item, BASE_CONFIG, now=NOW)
    assert result.decision == Decision.skipped
    assert "watchlist" in result.reason


def test_skipped_when_watchlist_protection_disabled():
    config = LibraryConfig(**{**BASE_CONFIG.__dict__, "watchlist_protection": False})
    item = BASE_ITEM.__class__(**{**BASE_ITEM.__dict__, "on_watchlist": True})
    result = evaluate_item(item, config, now=NOW)
    assert result.decision == Decision.candidate


def test_skipped_within_retention_period():
    item = BASE_ITEM.__class__(
        **{**BASE_ITEM.__dict__, "viewed_at": NOW - timedelta(days=10)}
    )
    result = evaluate_item(item, BASE_CONFIG, now=NOW)
    assert result.decision == Decision.skipped
    assert "10 days ago" in result.reason


def test_skipped_when_no_viewed_at():
    item = BASE_ITEM.__class__(**{**BASE_ITEM.__dict__, "viewed_at": None})
    result = evaluate_item(item, BASE_CONFIG, now=NOW)
    assert result.decision == Decision.skipped
    assert "viewedAt" in result.reason


def test_skipped_when_min_age_not_reached():
    item = BASE_ITEM.__class__(
        **{**BASE_ITEM.__dict__, "added_at": NOW - timedelta(days=1)}
    )
    result = evaluate_item(item, BASE_CONFIG, now=NOW)
    assert result.decision == Decision.skipped
    assert "minimum age" in result.reason


def test_protected_when_never_delete_exclusion():
    result = evaluate_item(
        BASE_ITEM, BASE_CONFIG, now=NOW, exclusion_type=ExclusionType.never_delete
    )
    assert result.decision == Decision.protected


def test_delete_next_overrides_retention_period():
    item = BASE_ITEM.__class__(
        **{**BASE_ITEM.__dict__, "viewed_at": NOW - timedelta(days=5)}
    )
    result = evaluate_item(
        item, BASE_CONFIG, now=NOW, exclusion_type=ExclusionType.delete_next
    )
    assert result.decision == Decision.candidate
