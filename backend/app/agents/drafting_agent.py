from app.agents.base import BaseAgent
from app.agents.memory_agent import MemoryAgent
from app.api.deps import DEMO_USER_EMAIL
from app.models.calendar_event import CalendarEvent
from app.models.email_thread import EmailThread
from app.models.enums import ActionStatus, ActionType
from app.models.followup import Followup
from app.models.proposed_action import ProposedAction
from app.prompts.followup_prompt import SYSTEM_PROMPT as FOLLOWUP_SYSTEM_PROMPT
from app.prompts.followup_prompt import build_followup_prompt
from app.prompts.thank_you_prompt import SYSTEM_PROMPT as THANK_YOU_SYSTEM_PROMPT
from app.prompts.thank_you_prompt import build_thank_you_prompt
from app.schemas.agent_io import DraftResult
from app.services.risk_engine import risk_level_for


def _primary_recipient(emails: list[str]) -> str:
    others = [e for e in emails if e and e != DEMO_USER_EMAIL]
    return others[0] if others else (emails[0] if emails else "unknown@example.com")


class DraftingAgent(BaseAgent):
    name = "DraftingAgent"

    def propose_thank_you(
        self, event: CalendarEvent, workflow: str = "thank_you_draft"
    ) -> ProposedAction:
        preferences = MemoryAgent(self.db, self.user).render_preferences()
        recipient = _primary_recipient([a.get("email", "") for a in event.attendees])
        event_type = event.event_type.value if event.event_type else "general_meeting"
        context = event.description or event.title

        prompt = build_thank_you_prompt(event.title, event_type, recipient, context, preferences)
        result = self._call_llm(
            workflow=workflow,
            system=THANK_YOU_SYSTEM_PROMPT,
            user_prompt=prompt,
            response_model=DraftResult,
            source_ids=[str(event.id)],
        )

        action = ProposedAction(
            user_id=self.user.id,
            action_type=ActionType.thank_you_draft,
            risk_level=risk_level_for(ActionType.thank_you_draft),
            status=ActionStatus.pending,
            payload={
                "subject": result.subject,
                "body": result.body,
                "tone": result.tone,
                "recipient": recipient,
            },
            reason=result.reasoning_summary,
            source_ids=[str(event.id)],
            related_event_id=event.id,
        )
        self.db.add(action)
        self.db.commit()
        self.db.refresh(action)
        return action

    def propose_followup(
        self, followup: Followup, workflow: str = "follow_up_draft"
    ) -> ProposedAction:
        preferences = MemoryAgent(self.db, self.user).render_preferences()

        thread: EmailThread | None = None
        if followup.thread_id:
            thread = self.db.get(EmailThread, followup.thread_id)
        event: CalendarEvent | None = None
        if followup.event_id:
            event = self.db.get(CalendarEvent, followup.event_id)

        title = thread.subject if thread else (event.title if event else "Follow-up")
        context = (thread.snippet if thread else None) or (event.description if event else "") or title
        recipient_pool = thread.participants if thread else [a.get("email", "") for a in (event.attendees if event else [])]
        recipient = _primary_recipient(recipient_pool)

        prompt = build_followup_prompt(title, recipient, context, preferences)
        result = self._call_llm(
            workflow=workflow,
            system=FOLLOWUP_SYSTEM_PROMPT,
            user_prompt=prompt,
            response_model=DraftResult,
            source_ids=[str(followup.id)],
        )

        action = ProposedAction(
            user_id=self.user.id,
            action_type=ActionType.follow_up_draft,
            risk_level=risk_level_for(ActionType.follow_up_draft),
            status=ActionStatus.pending,
            payload={
                "subject": result.subject,
                "body": result.body,
                "tone": result.tone,
                "recipient": recipient,
            },
            reason=result.reasoning_summary,
            source_ids=[str(followup.id)],
            related_event_id=followup.event_id,
            related_thread_id=followup.thread_id,
        )
        self.db.add(action)
        self.db.commit()
        self.db.refresh(action)
        return action
