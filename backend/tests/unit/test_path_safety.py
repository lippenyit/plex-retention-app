# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Unit tests for the filesystem path safety utilities.
# Critical: these tests verify the security boundary that prevents files
# from being deleted outside allowed roots.

import pytest

from backend.app.utils.paths import is_path_allowed, parse_allowed_paths


def test_path_within_allowed_root_is_allowed():
    assert is_path_allowed("/media/movies/Film/film.mkv", ["/media/movies"])


def test_path_outside_all_roots_is_blocked():
    assert not is_path_allowed("/etc/passwd", ["/media/movies"])


def test_path_outside_allowed_root_same_prefix_is_blocked():
    # /media/movies_other should not be allowed under /media/movies
    assert not is_path_allowed("/media/movies_other/file.mkv", ["/media/movies"])


def test_empty_allowed_roots_blocks_all():
    assert not is_path_allowed("/media/movies/film.mkv", [])


def test_multiple_roots_first_match():
    assert is_path_allowed(
        "/media/4k/Film/film.mkv",
        ["/media/movies", "/media/4k"]
    )


def test_parse_allowed_paths_pipe_separated():
    result = parse_allowed_paths("/media/movies|/media/4k")
    assert result == ["/media/movies", "/media/4k"]


def test_parse_allowed_paths_empty():
    assert parse_allowed_paths(None) == []
    assert parse_allowed_paths("") == []


def test_parse_allowed_paths_trims_whitespace():
    result = parse_allowed_paths(" /media/movies | /media/4k ")
    assert result == ["/media/movies", "/media/4k"]
