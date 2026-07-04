from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.followup import Followup
from app.models.user import User
from app.schemas.common import ORMBase

router = APIRouter(prefix="/followups", tags=["followups"])


class FollowupOut(ORMBase):
    id: str
    thread_id: str | None = None
    event_id: str | None = None
    meeting_type: str | None = None
    state: str
    due_date: str


@router.get("", response_model=list[FollowupOut])
def list_followups(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    followups = db.scalars(
        select(Followup).where(Followup.user_id == user.id).order_by(Followup.due_date)
    ).all()
    return [
        FollowupOut(
            id=str(f.id),
            thread_id=str(f.thread_id) if f.thread_id else None,
            event_id=str(f.event_id) if f.event_id else None,
            meeting_type=f.meeting_type,
            state=f.state.value if hasattr(f.state, "value") else f.state,
            due_date=f.due_date.isoformat(),
        )
        for f in followups
    ]
