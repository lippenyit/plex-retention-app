# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# QuarantineItem ORM model: tracks files that have been moved to the quarantine
# directory but not yet permanently deleted.
# Includes original path for restoration and scheduled deletion timestamp.

from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.session import Base


class QuarantineItem(Base):
    __tablename__ = "quarantine_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    plex_item_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    plex_library_id: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Original location before quarantine move
    original_path: Mapped[str] = mapped_column(Text, nullable=False)
    # Current location inside the quarantine directory
    quarantine_path: Mapped[str] = mapped_column(Text, nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)

    quarantined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # When this item will be permanently deleted (quarantined_at + library quarantine_days)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Set to True once permanently deleted
    permanently_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Set to True if admin manually restored the file
    restored: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    restored_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
