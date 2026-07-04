import uuid

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import LogStatus, RiskLevel
from app.models.mixins import TimestampMixin, UUIDPKMixin


class AgentActionLog(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "agent_action_logs"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    workflow: Mapped[str] = mapped_column(String(255))
    agent: Mapped[str] = mapped_column(String(255))
    tool: Mapped[str | None] = mapped_column(String(255), nullable=True)
    input_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    output_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_ids: Mapped[list] = mapped_column(JSON, default=list)
    risk_level: Mapped[RiskLevel | None] = mapped_column(
        Enum(RiskLevel, name="log_risk_level"), nullable=True
    )
    status: Mapped[LogStatus] = mapped_column(Enum(LogStatus, name="log_status"))
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
