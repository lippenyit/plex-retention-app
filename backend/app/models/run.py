# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Run and RunItem ORM models for retention job history.
# Run: one execution of the retention engine (scheduled or manual).
# RunItem: one movie decision record within that run (the audit trail).

from datetime import datetime
from enum import Enum

from sqlalchemy import BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.session import Base


class RunStatus(str, Enum):
    running = "running"
    completed = "completed"
    failed = "failed"


class RunTrigger(str, Enum):
    scheduled = "scheduled"
    manual = "manual"
    dry_run_manual = "dry_run_manual"


class ItemDecision(str, Enum):
    quarantined = "quarantined"
    deleted = "deleted"
    skipped = "skipped"
    error = "error"


class Run(Base):
    __tablename__ = "runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    trigger: Mapped[str] = mapped_column(String(20), nullable=False, default=RunTrigger.scheduled)
    is_dry_run: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=RunStatus.running)

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Summary counters
    scanned_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    candidate_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    actioned_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skipped_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Total bytes freed (or would-be freed in dry-run)
    bytes_freed: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)

    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    items: Mapped[list["RunItem"]] = relationship("RunItem", back_populates="run", lazy="select")


class RunItem(Base):
    __tablename__ = "run_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), nullable=False)

    plex_item_id: Mapped[str] = mapped_column(String(50), nullable=False)
    plex_library_id: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    file_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)

    added_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    viewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    retention_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    on_watchlist: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    decision: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(500), nullable=True)

    run: Mapped["Run"] = relationship("Run", back_populates="items")
