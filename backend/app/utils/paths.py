# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Filesystem path safety utilities.
# Critical: all file operations must pass through is_path_allowed() before
# touching the filesystem. This prevents the retention engine from ever
# deleting files outside the admin-configured allowed roots.

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def resolve_safe(path: str | Path) -> Path | None:
    """Resolves a path to its real absolute form.

    Returns None if the path cannot be resolved (e.g. broken symlink that
    points outside an allowed root). We do not follow symlinks that escape
    the allowed roots — those are blocked at the is_path_allowed() check.
    """
    try:
        return Path(path).resolve()
    except Exception as exc:
        logger.warning("Could not resolve path %s: %s", path, exc)
        return None


def is_path_allowed(path: str | Path, allowed_roots: list[str]) -> bool:
    """Returns True only if path is strictly under one of the allowed_roots.

    This is the single chokepoint that enforces filesystem boundaries.
    No file is ever moved or deleted unless this function returns True.
    """
    if not allowed_roots:
        return False

    resolved = resolve_safe(path)
    if resolved is None:
        return False

    for root in allowed_roots:
        resolved_root = resolve_safe(root)
        if resolved_root is None:
            continue
        try:
            resolved.relative_to(resolved_root)
            return True
        except ValueError:
            continue

    logger.warning(
        "Path %s is outside all allowed roots %s — operation blocked", path, allowed_roots
    )
    return False


def parse_allowed_paths(raw: str | None) -> list[str]:
    """Parses the pipe-separated allowed_paths string stored in the Library model."""
    if not raw:
        return []
    return [p.strip() for p in raw.split("|") if p.strip()]
