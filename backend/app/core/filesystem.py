# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Safe filesystem operations for the retention engine.
# All move/delete operations are logged and path-checked before execution.
# This module never operates on paths that haven't been verified by
# utils/paths.py is_path_allowed().

import logging
import shutil
from pathlib import Path

from backend.app.utils.paths import is_path_allowed, resolve_safe

logger = logging.getLogger(__name__)


class FilesystemError(Exception):
    pass


def move_to_quarantine(
    source_path: str,
    quarantine_root: str,
    allowed_roots: list[str],
) -> str:
    """Moves a file to the quarantine directory.

    Returns the quarantine path on success.
    Raises FilesystemError on failure or if the path is not allowed.
    """
    if not is_path_allowed(source_path, allowed_roots):
        raise FilesystemError(
            f"move_to_quarantine: source path not in allowed roots: {source_path}"
        )

    src = resolve_safe(source_path)
    if src is None or not src.exists():
        raise FilesystemError(f"move_to_quarantine: source does not exist: {source_path}")

    # Mirror the relative path inside quarantine to avoid name collisions
    try:
        # e.g. /media/4k/Movie.mkv → /quarantine/media/4k/Movie.mkv
        rel = src.relative_to("/")
    except ValueError:
        rel = Path(src.name)

    dest = Path(quarantine_root) / rel
    dest.parent.mkdir(parents=True, exist_ok=True)

    # Avoid overwriting an existing quarantine entry
    if dest.exists():
        dest = dest.with_stem(f"{dest.stem}_dup")

    logger.info("Moving %s → %s", src, dest)
    shutil.move(str(src), str(dest))
    return str(dest)


def delete_file(
    path: str,
    allowed_roots: list[str],
) -> None:
    """Permanently deletes a single file.

    Raises FilesystemError if the path is not allowed or the file is missing.
    """
    if not is_path_allowed(path, allowed_roots):
        raise FilesystemError(f"delete_file: path not in allowed roots: {path}")

    resolved = resolve_safe(path)
    if resolved is None or not resolved.exists():
        raise FilesystemError(f"delete_file: file does not exist: {path}")

    logger.warning("Permanently deleting %s", resolved)
    resolved.unlink()
