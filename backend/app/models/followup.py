import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import FollowupState
from app.models.mixins import TimestampMixin, UUIDPKMixin


class Followup(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "followups"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    seed_key: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    thread_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("email_threads.id"), nullable=True
    )
    event_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("calendar_events.id"), nullable=True
    )
    meeting_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[FollowupState] = mapped_column(Enum(FollowupState, name="followup_state"))
    due_date: Mapped[date] = mapped_column(Date)
    last_checked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
