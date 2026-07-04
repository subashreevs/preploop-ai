import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.graphs.meeting_prep_graph import build_meeting_prep_graph
from app.agents.meeting_detection_agent import MeetingDetectionAgent
from app.api.deps import get_current_user, get_db, get_llm_client
from app.llm.client import LLMClient
from app.models.calendar_event import CalendarEvent
from app.models.prep_brief import PrepBrief
from app.models.user import User
from app.schemas.meeting import CalendarEventOut
from app.schemas.prep_brief import PrepBriefOut

router = APIRouter(prefix="/meetings", tags=["meetings"])


def _get_owned_event(db: Session, event_id: uuid.UUID, user: User) -> CalendarEvent:
    event = db.get(CalendarEvent, event_id)
    if event is None or event.user_id != user.id:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.get("", response_model=list[CalendarEventOut])
def list_meetings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    events = db.scalars(
        select(CalendarEvent)
        .where(CalendarEvent.user_id == user.id)
        .order_by(CalendarEvent.start_time)
    ).all()
    return events


@router.get("/{event_id}", response_model=CalendarEventOut)
def get_meeting(
    event_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return _get_owned_event(db, event_id, user)


@router.post("/{event_id}/detect-type", response_model=CalendarEventOut)
def detect_type(
    event_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    llm: LLMClient = Depends(get_llm_client),
):
    event = _get_owned_event(db, event_id, user)
    MeetingDetectionAgent(db, user, llm).run(event)
    db.refresh(event)
    return event


@router.post("/{event_id}/generate-prep", response_model=PrepBriefOut)
def generate_prep(
    event_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    llm: LLMClient = Depends(get_llm_client),
):
    event = _get_owned_event(db, event_id, user)
    graph = build_meeting_prep_graph()
    final_state = graph.invoke({"db": db, "user": user, "llm": llm, "event": event})

    brief_result = final_state["brief"]
    event_type = final_state["meeting_type_result"].event_type.value
    brief_type = "interview" if event_type in {"interview", "recruiter_call", "technical_interview"} else "general_meeting"

    brief = PrepBrief(
        user_id=user.id,
        event_id=event.id,
        brief_type=brief_type,
        title=brief_result.title,
        content=brief_result.model_dump(mode="json"),
        sources=final_state["source_ids"],
    )
    db.add(brief)
    event.prep_status = "ready"
    db.commit()
    db.refresh(brief)
    return brief
