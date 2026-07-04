from datetime import date

from app.agents.base import BaseAgent
from app.agents.drafting_agent import DraftingAgent
from app.models.calendar_event import CalendarEvent
from app.models.followup import Followup
from app.models.proposed_action import ProposedAction
from app.services.followup_rules import calculate_followup_due_date
from app.services.user_preferences import get_followup_delay_overrides


class FollowUpAgent(BaseAgent):
    """Tracks follow-up state and, once a follow-up is due, delegates to
    DraftingAgent to produce the actual draft (still gated behind approval)."""

    name = "FollowUpAgent"

    def create_followup(
        self,
        event: CalendarEvent | None = None,
        thread_id=None,
        meeting_type: str | None = None,
        from_date: date | None = None,
        workflow: str = "followup_scheduling",
    ) -> Followup:
        overrides = get_followup_delay_overrides(self.db, self.user)
        due_date = calculate_followup_due_date(
            meeting_type, from_date or date.today(), overrides=overrides
        )

        def _create():
            followup = Followup(
                user_id=self.user.id,
                thread_id=thread_id,
                event_id=event.id if event else None,
                meeting_type=meeting_type,
                state="waiting_on_other_person",
                due_date=due_date,
            )
            self.db.add(followup)
            self.db.commit()
            self.db.refresh(followup)
            return followup

        return self._call_tool(
            workflow=workflow,
            tool="db.create_followup",
            input_summary=f"meeting_type={meeting_type} due_date={due_date}",
            fn=_create,
            source_ids=[str(event.id)] if event else [],
        )

    def refresh_state(self, followup: Followup, workflow: str = "followup_check") -> Followup:
        def _refresh():
            if followup.state.value in ("waiting_on_other_person", "thank_you_sent"):
                if followup.due_date <= date.today():
                    followup.state = "followup_due"
                    self.db.commit()
                    self.db.refresh(followup)
            return followup

        return self._call_tool(
            workflow=workflow,
            tool="db.refresh_followup_state",
            input_summary=f"followup={followup.id}",
            fn=_refresh,
            source_ids=[str(followup.id)],
        )

    def propose_followup_draft(
        self, followup: Followup, workflow: str = "followup_draft"
    ) -> ProposedAction:
        return DraftingAgent(self.db, self.user, self.llm).propose_followup(
            followup, workflow=workflow
        )
