import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import EventType, PrepStatus
from app.models.mixins import TimestampMixin, UUIDPKMixin


class CalendarEvent(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "calendar_events"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    google_event_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    seed_key: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)

    title: Mapped[str] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    attendees: Mapped[list] = mapped_column(JSON, default=list)
    organizer_email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    meeting_link: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    location: Mapped[str | None] = mapped_column(String(500), nullable=True)

    event_type: Mapped[EventType | None] = mapped_column(
        Enum(EventType, name="event_type"), nullable=True
    )
    related_thread_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("email_threads.id"), nullable=True
    )
    related_doc_ids: Mapped[list] = mapped_column(JSON, default=list)
    prep_status: Mapped[PrepStatus] = mapped_column(
        Enum(PrepStatus, name="prep_status"), default=PrepStatus.not_started
    )
