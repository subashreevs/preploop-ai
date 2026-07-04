import uuid

from app.models.enums import BriefType
from app.schemas.common import ORMBase


class PrepBriefOut(ORMBase):
    id: uuid.UUID
    event_id: uuid.UUID
    brief_type: BriefType
    title: str
    content: dict
    sources: list
    helpfulness_rating: int | None


class PrepBriefFeedbackIn(ORMBase):
    helpfulness_rating: int
