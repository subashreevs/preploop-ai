import uuid
from datetime import datetime

from app.models.enums import LogStatus, RiskLevel
from app.schemas.common import ORMBase


class AgentActionLogOut(ORMBase):
    id: uuid.UUID
    workflow: str
    agent: str
    tool: str | None
    input_summary: str | None
    output_summary: str | None
    source_ids: list
    risk_level: RiskLevel | None
    status: LogStatus
    latency_ms: int | None
    error_message: str | None
    created_at: datetime


class MetricsOut(ORMBase):
    emails_triaged: int
    meetings_prepared: int
    drafts_generated: int
    drafts_accepted: int
    drafts_rejected: int
    followups_created: int
    classification_correction_rate: float | None
    average_latency_ms: float | None
    tool_call_success_rate: float | None


class FeedbackIn(ORMBase):
    target_type: str
    target_id: uuid.UUID
    rating: int | None = None
    correct: bool | None = None
    corrected_value: dict | None = None
    comment: str | None = None
