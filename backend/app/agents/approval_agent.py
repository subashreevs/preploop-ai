from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.agent_action_log import AgentActionLog
from app.models.enums import ActionStatus, LogStatus
from app.models.proposed_action import ProposedAction
from app.models.user import User
from app.services.risk_engine import can_execute, can_transition


class ApprovalAgent:
    """Enforces the approval-queue state machine and logs every decision.

    Not a BaseAgent subclass - it never calls the LLM, it only gates and
    records human decisions on already-proposed actions.
    """

    name = "ApprovalAgent"

    def __init__(self, db: Session, user: User):
        self.db = db
        self.user = user

    def _log(self, workflow: str, output_summary: str, status: LogStatus = LogStatus.success) -> None:
        log = AgentActionLog(
            user_id=self.user.id,
            workflow=workflow,
            agent=self.name,
            tool="approval.transition",
            input_summary=None,
            output_summary=output_summary,
            source_ids=[],
            risk_level=None,
            status=status,
            latency_ms=0,
        )
        self.db.add(log)
        self.db.commit()

    def transition(self, action: ProposedAction, target: ActionStatus) -> ProposedAction:
        if not can_transition(action.status, target):
            self._log(
                "approval_queue",
                f"Rejected transition {action.status}->{target} for action {action.id}",
                status=LogStatus.failed,
            )
            raise ValueError(f"Cannot transition action from {action.status} to {target}")
        action.status = target
        action.decided_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(action)
        self._log("approval_queue", f"Action {action.id} moved to {target.value}")
        return action

    def execute(self, action: ProposedAction) -> ProposedAction:
        if not can_execute(action.status):
            self._log(
                "approval_queue",
                f"Blocked execution of unapproved action {action.id}",
                status=LogStatus.failed,
            )
            raise ValueError("Action must be approved before it can be executed")
        action.status = ActionStatus.executed
        action.executed_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(action)
        self._log("approval_queue", f"Executed action {action.id} (demo mode - simulated, no real send)")
        return action
