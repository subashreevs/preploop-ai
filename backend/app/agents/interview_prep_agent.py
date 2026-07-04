from app.agents.base import BaseAgent
from app.agents.memory_agent import MemoryAgent
from app.models.calendar_event import CalendarEvent
from app.prompts.interview_prep_prompt import SYSTEM_PROMPT, build_interview_prep_prompt
from app.schemas.agent_io import PrepBriefResult


class InterviewPrepAgent(BaseAgent):
    name = "InterviewPrepAgent"

    def run(
        self,
        event: CalendarEvent,
        sources_text: str,
        source_ids: list[str],
        company_or_org: str | None = None,
        workflow: str = "interview_prep",
    ) -> PrepBriefResult:
        preferences = MemoryAgent(self.db, self.user).render_preferences()
        event_type = event.event_type.value if event.event_type else "interview"
        prompt = build_interview_prep_prompt(
            event.title, company_or_org, event_type, sources_text, preferences
        )

        return self._call_llm(
            workflow=workflow,
            system=SYSTEM_PROMPT,
            user_prompt=prompt,
            response_model=PrepBriefResult,
            source_ids=source_ids,
        )
