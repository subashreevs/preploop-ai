import uuid
from datetime import datetime

from app.models.enums import EventType, PrepStatus
from app.schemas.common import ORMBase


class CalendarEventOut(ORMBase):
    id: uuid.UUID
    title: str
    description: str | None
    attendees: list[dict]
    organizer_email: str | None
    start_time: datetime
    end_time: datetime
    meeting_link: str | None
    location: str | None
    event_type: EventType | None
    related_thread_id: uuid.UUID | None
    prep_status: PrepStatus
    followup_status: str | None = None
