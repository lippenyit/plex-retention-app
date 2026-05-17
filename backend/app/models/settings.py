# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# AppSettings ORM model: stores global application configuration in the database.
# Key-value table so settings can be added without schema migrations.
# Values are stored as strings; the service layer handles type conversion.

from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.session import Base


class AppSettings(Base):
    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
