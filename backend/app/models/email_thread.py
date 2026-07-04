import uuid
from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Enum, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import EmailCategory, EmailPriority
from app.models.mixins import TimestampMixin, UUIDPKMixin


class EmailThread(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "email_threads"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    gmail_thread_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    seed_key: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)

    subject: Mapped[str] = mapped_column(String(500))
    snippet: Mapped[str | None] = mapped_column(Text, nullable=True)
    participants: Mapped[list] = mapped_column(JSON, default=list)
    last_message_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    raw_messages: Mapped[list] = mapped_column(JSON, default=list)

    category: Mapped[EmailCategory | None] = mapped_column(
        Enum(EmailCategory, name="email_category"), nullable=True
    )
    priority: Mapped[EmailPriority | None] = mapped_column(
        Enum(EmailPriority, name="email_priority"), nullable=True
    )
    suggested_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    needs_human_review: Mapped[bool] = mapped_column(default=False)
