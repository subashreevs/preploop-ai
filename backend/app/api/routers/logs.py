from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.evaluation_agent import EvaluationAgent
from app.api.deps import get_current_user, get_db
from app.models.agent_action_log import AgentActionLog
from app.models.user import User
from app.schemas.log import AgentActionLogOut, FeedbackIn, MetricsOut

router = APIRouter(tags=["logs"])


@router.get("/logs", response_model=list[AgentActionLogOut])
def list_logs(
    limit: int = 100, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    logs = db.scalars(
        select(AgentActionLog)
        .where(AgentActionLog.user_id == user.id)
        .order_by(AgentActionLog.created_at.desc())
        .limit(limit)
    ).all()
    return logs


@router.get("/metrics", response_model=MetricsOut)
def get_metrics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return EvaluationAgent(db, user).compute_metrics()


@router.post("/feedback", status_code=201)
def submit_feedback(
    payload: FeedbackIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    feedback = EvaluationAgent(db, user).record_feedback(payload)
    return {"id": str(feedback.id), "message": "Feedback recorded"}
