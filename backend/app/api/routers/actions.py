import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.approval_agent import ApprovalAgent
from app.agents.drafting_agent import DraftingAgent
from app.agents.followup_agent import FollowUpAgent
from app.api.deps import get_current_user, get_db, get_llm_client
from app.llm.client import LLMClient
from app.models.calendar_event import CalendarEvent
from app.models.enums import ActionStatus
from app.models.followup import Followup
from app.models.proposed_action import ProposedAction
from app.models.user import User
from app.schemas.action import (
    ActionEditIn,
    ProposedActionOut,
    ProposeFollowUpIn,
    ProposeThankYouIn,
)

router = APIRouter(prefix="/actions", tags=["actions"])


def _get_owned_action(db: Session, action_id: uuid.UUID, user: User) -> ProposedAction:
    action = db.get(ProposedAction, action_id)
    if action is None or action.user_id != user.id:
        raise HTTPException(status_code=404, detail="Proposed action not found")
    return action


@router.post("/propose-thank-you", response_model=ProposedActionOut)
def propose_thank_you(
    payload: ProposeThankYouIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    llm: LLMClient = Depends(get_llm_client),
):
    event = db.get(CalendarEvent, payload.event_id)
    if event is None or event.user_id != user.id:
        raise HTTPException(status_code=404, detail="Calendar event not found")
    return DraftingAgent(db, user, llm).propose_thank_you(event)


@router.post("/propose-follow-up", response_model=ProposedActionOut)
def propose_follow_up(
    payload: ProposeFollowUpIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    llm: LLMClient = Depends(get_llm_client),
):
    followup = db.get(Followup, payload.followup_id)
    if followup is None or followup.user_id != user.id:
        raise HTTPException(status_code=404, detail="Follow-up not found")
    return FollowUpAgent(db, user, llm).propose_followup_draft(followup)


@router.get("/pending", response_model=list[ProposedActionOut])
def list_pending_actions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    # Includes approved/edited alongside pending so the approval queue UI can
    # still surface actions awaiting execution, not just awaiting a decision.
    actions = db.scalars(
        select(ProposedAction)
        .where(
            ProposedAction.user_id == user.id,
            ProposedAction.status.in_(
                [ActionStatus.pending, ActionStatus.edited, ActionStatus.approved]
            ),
        )
        .order_by(ProposedAction.created_at.desc())
    ).all()
    return actions


@router.post("/{action_id}/approve", response_model=ProposedActionOut)
def approve_action(
    action_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    action = _get_owned_action(db, action_id, user)
    try:
        return ApprovalAgent(db, user).transition(action, ActionStatus.approved)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{action_id}/reject", response_model=ProposedActionOut)
def reject_action(
    action_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    action = _get_owned_action(db, action_id, user)
    try:
        return ApprovalAgent(db, user).transition(action, ActionStatus.rejected)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{action_id}/edit", response_model=ProposedActionOut)
def edit_action(
    action_id: uuid.UUID,
    payload: ActionEditIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    action = _get_owned_action(db, action_id, user)
    action.payload = payload.payload
    try:
        return ApprovalAgent(db, user).transition(action, ActionStatus.edited)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{action_id}/execute", response_model=ProposedActionOut)
def execute_action(
    action_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    action = _get_owned_action(db, action_id, user)
    # Demo mode always simulates execution - no real email is ever sent here.
    # Real Gmail draft creation is wired in Phase 5, still gated on 'approved'.
    try:
        return ApprovalAgent(db, user).execute(action)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
