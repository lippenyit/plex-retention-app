# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Exclusion ORM model: manual per-movie overrides set by the admin.
# Stores "never delete", "ignore once", or "delete after next scan" decisions.
# These are kept in the internal DB rather than written back to Plex metadata.

from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.session import Base


class ExclusionType(str, Enum):
    never_delete = "never_delete"
    ignore_once = "ignore_once"
    delete_next = "delete_next"


class Exclusion(Base):
    __tablename__ = "exclusions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    plex_item_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    plex_library_id: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)

    exclusion_type: Mapped[str] = mapped_column(String(20), nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
