import uuid
from datetime import datetime

from app.models.enums import ActionStatus, ActionType, RiskLevel
from app.schemas.common import ORMBase


class ProposedActionOut(ORMBase):
    id: uuid.UUID
    action_type: ActionType
    risk_level: RiskLevel
    status: ActionStatus
    payload: dict
    reason: str | None
    source_ids: list
    related_event_id: uuid.UUID | None
    related_thread_id: uuid.UUID | None
    created_at: datetime
    decided_at: datetime | None
    executed_at: datetime | None


class ActionEditIn(ORMBase):
    payload: dict


class ProposeThankYouIn(ORMBase):
    event_id: uuid.UUID


class ProposeFollowUpIn(ORMBase):
    followup_id: uuid.UUID
