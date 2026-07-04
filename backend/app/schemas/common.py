import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserOut(ORMBase):
    id: uuid.UUID
    email: str
    name: str
    is_demo: bool
    created_at: datetime


class MeOut(UserOut):
    demo_mode: bool
