from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.agent_action_log import AgentActionLog
from app.models.enums import ActionStatus, LogStatus
from app.models.feedback import Feedback
from app.models.proposed_action import ProposedAction
from app.models.user import User
from app.schemas.log import FeedbackIn, MetricsOut


class EvaluationAgent:
    """Records user feedback and computes acceptance/quality metrics.

    Not a BaseAgent subclass - it never calls the LLM, it only aggregates
    signals that were already logged/stored by other agents.
    """

    name = "EvaluationAgent"

    def __init__(self, db: Session, user: User):
        self.db = db
        self.user = user

    def record_feedback(self, payload: FeedbackIn) -> Feedback:
        feedback = Feedback(
            user_id=self.user.id,
            target_type=payload.target_type,
            target_id=payload.target_id,
            rating=payload.rating,
            correct=payload.correct,
            corrected_value=payload.corrected_value,
            comment=payload.comment,
        )
        self.db.add(feedback)
        self.db.commit()
        self.db.refresh(feedback)
        return feedback

    def compute_metrics(self) -> MetricsOut:
        db, user = self.db, self.user

        def count_logs(**filters):
            stmt = select(func.count()).select_from(AgentActionLog).where(
                AgentActionLog.user_id == user.id
            )
            for key, value in filters.items():
                stmt = stmt.where(getattr(AgentActionLog, key) == value)
            return db.scalar(stmt) or 0

        emails_triaged = count_logs(agent="InboxTriageAgent", status=LogStatus.success)
        meetings_prepared = count_logs(
            agent="InterviewPrepAgent", status=LogStatus.success
        ) + count_logs(agent="MeetingPrepAgent", status=LogStatus.success)
        drafts_generated = count_logs(agent="DraftingAgent", status=LogStatus.success)

        drafts_accepted = db.scalar(
            select(func.count()).select_from(ProposedAction).where(
                ProposedAction.user_id == user.id, ProposedAction.status == ActionStatus.executed
            )
        ) or 0
        drafts_rejected = db.scalar(
            select(func.count()).select_from(ProposedAction).where(
                ProposedAction.user_id == user.id, ProposedAction.status == ActionStatus.rejected
            )
        ) or 0

        followups_created = count_logs(agent="FollowUpAgent", status=LogStatus.success)

        correction_feedback = db.scalars(
            select(Feedback).where(Feedback.user_id == user.id, Feedback.correct.is_not(None))
        ).all()
        classification_correction_rate = None
        if correction_feedback:
            incorrect = sum(1 for f in correction_feedback if f.correct is False)
            classification_correction_rate = incorrect / len(correction_feedback)

        avg_latency = db.scalar(
            select(func.avg(AgentActionLog.latency_ms)).where(AgentActionLog.user_id == user.id)
        )

        total_calls = db.scalar(
            select(func.count()).select_from(AgentActionLog).where(
                AgentActionLog.user_id == user.id
            )
        ) or 0
        success_calls = count_logs(status=LogStatus.success)
        tool_call_success_rate = (success_calls / total_calls) if total_calls else None

        return MetricsOut(
            emails_triaged=emails_triaged,
            meetings_prepared=meetings_prepared,
            drafts_generated=drafts_generated,
            drafts_accepted=drafts_accepted,
            drafts_rejected=drafts_rejected,
            followups_created=followups_created,
            classification_correction_rate=classification_correction_rate,
            average_latency_ms=float(avg_latency) if avg_latency is not None else None,
            tool_call_success_rate=tool_call_success_rate,
        )
