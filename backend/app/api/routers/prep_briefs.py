import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.prep_brief import PrepBrief
from app.models.user import User
from app.schemas.prep_brief import PrepBriefFeedbackIn, PrepBriefOut

router = APIRouter(prefix="/prep-briefs", tags=["prep-briefs"])


@router.get("", response_model=list[PrepBriefOut])
def list_prep_briefs(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    briefs = db.scalars(
        select(PrepBrief).where(PrepBrief.user_id == user.id).order_by(PrepBrief.created_at.desc())
    ).all()
    return briefs


@router.get("/{brief_id}", response_model=PrepBriefOut)
def get_prep_brief(
    brief_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    brief = db.get(PrepBrief, brief_id)
    if brief is None or brief.user_id != user.id:
        raise HTTPException(status_code=404, detail="Prep brief not found")
    return brief


@router.post("/{brief_id}/feedback", response_model=PrepBriefOut)
def submit_prep_brief_feedback(
    brief_id: uuid.UUID,
    payload: PrepBriefFeedbackIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    brief = db.get(PrepBrief, brief_id)
    if brief is None or brief.user_id != user.id:
        raise HTTPException(status_code=404, detail="Prep brief not found")
    brief.helpfulness_rating = payload.helpfulness_rating
    db.commit()
    db.refresh(brief)
    return brief
