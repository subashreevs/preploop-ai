from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.agent_action_log import AgentActionLog
from app.models.calendar_event import CalendarEvent
from app.models.email_thread import EmailThread
from app.models.enums import ActionStatus, EmailCategory
from app.models.followup import Followup
from app.models.proposed_action import ProposedAction
from app.models.user import User
from app.schemas.action import ProposedActionOut
from app.schemas.email import EmailThreadOut
from app.schemas.log import AgentActionLogOut
from app.schemas.meeting import CalendarEventOut

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def _dashboard_payload(db: Session, user: User) -> dict:
    now = datetime.now(timezone.utc)
    week_from_now = now + timedelta(days=7)

    upcoming_meetings = db.scalars(
        select(CalendarEvent)
        .where(CalendarEvent.user_id == user.id, CalendarEvent.start_time >= now)
        .order_by(CalendarEvent.start_time)
        .limit(20)
    ).all()

    today_meetings = [
        m for m in upcoming_meetings if m.start_time.date() == now.date()
    ]

    interview_types = {"interview", "recruiter_call", "technical_interview"}
    interview_prep = [
        m for m in upcoming_meetings if m.event_type and m.event_type.value in interview_types
    ]

    needs_reply = db.scalars(
        select(EmailThread).where(
            EmailThread.user_id == user.id,
            EmailThread.category.in_([EmailCategory.needs_reply, EmailCategory.urgent]),
        ).order_by(EmailThread.last_message_at.desc().nulls_last()).limit(20)
    ).all()

    waiting_on_others = db.scalars(
        select(EmailThread).where(
            EmailThread.user_id == user.id,
            EmailThread.category == EmailCategory.waiting_on_someone,
        ).order_by(EmailThread.last_message_at.desc().nulls_last()).limit(20)
    ).all()

    thank_you_drafts = db.scalars(
        select(ProposedAction).where(
            ProposedAction.user_id == user.id,
            ProposedAction.action_type == "thank_you_draft",
            ProposedAction.status == ActionStatus.pending,
        ).order_by(ProposedAction.created_at.desc())
    ).all()

    followups_due = db.scalars(
        select(Followup).where(
            Followup.user_id == user.id,
            Followup.due_date <= week_from_now.date(),
            Followup.state == "followup_due",
        ).order_by(Followup.due_date)
    ).all()

    recent_logs = db.scalars(
        select(AgentActionLog)
        .where(AgentActionLog.user_id == user.id)
        .order_by(AgentActionLog.created_at.desc())
        .limit(20)
    ).all()

    return {
        "today": [CalendarEventOut.model_validate(m) for m in today_meetings],
        "upcoming_meetings": [CalendarEventOut.model_validate(m) for m in upcoming_meetings],
        "interview_prep": [CalendarEventOut.model_validate(m) for m in interview_prep],
        "needs_reply": [EmailThreadOut.model_validate(t) for t in needs_reply],
        "waiting_on_others": [EmailThreadOut.model_validate(t) for t in waiting_on_others],
        "thank_you_drafts": [ProposedActionOut.model_validate(a) for a in thank_you_drafts],
        "followups_due": [
            {
                "id": str(f.id),
                "thread_id": str(f.thread_id) if f.thread_id else None,
                "event_id": str(f.event_id) if f.event_id else None,
                "state": f.state,
                "due_date": f.due_date.isoformat(),
            }
            for f in followups_due
        ],
        "agent_activity": [AgentActionLogOut.model_validate(log) for log in recent_logs],
    }


@router.get("")
def get_dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _dashboard_payload(db, user)


@router.get("/today")
def get_dashboard_today(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    payload = _dashboard_payload(db, user)
    return {"today": payload["today"]}


@router.get("/upcoming")
def get_dashboard_upcoming(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    payload = _dashboard_payload(db, user)
    return {"upcoming_meetings": payload["upcoming_meetings"]}
