import uuid

from app.schemas.common import ORMBase


class UserPreferenceOut(ORMBase):
    id: uuid.UUID
    key: str
    value: dict


class UserPreferenceIn(ORMBase):
    key: str
    value: dict


class UserPreferenceUpdateIn(ORMBase):
    value: dict
