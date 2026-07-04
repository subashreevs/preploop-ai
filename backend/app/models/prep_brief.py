import uuid

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import BriefType
from app.models.mixins import TimestampMixin, UUIDPKMixin


class PrepBrief(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "prep_briefs"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    event_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("calendar_events.id"), index=True
    )
    brief_type: Mapped[BriefType] = mapped_column(Enum(BriefType, name="brief_type"))
    title: Mapped[str] = mapped_column(String(500))
    content: Mapped[dict] = mapped_column(JSON, default=dict)
    sources: Mapped[list] = mapped_column(JSON, default=list)
    helpfulness_rating: Mapped[int | None] = mapped_column(Integer, nullable=True)
