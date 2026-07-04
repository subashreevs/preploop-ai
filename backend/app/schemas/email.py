import uuid
from datetime import date, datetime

from app.models.enums import EmailCategory, EmailPriority
from app.schemas.common import ORMBase


class EmailThreadOut(ORMBase):
    id: uuid.UUID
    subject: str
    snippet: str | None
    participants: list[str]
    last_message_at: datetime | None
    category: EmailCategory | None
    priority: EmailPriority | None
    suggested_action: str | None
    deadline: date | None
    confidence: float | None
    needs_human_review: bool


class EmailThreadDetailOut(EmailThreadOut):
    raw_messages: list[dict]
