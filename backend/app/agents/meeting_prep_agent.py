from app.agents.base import BaseAgent
from app.agents.memory_agent import MemoryAgent
from app.models.calendar_event import CalendarEvent
from app.prompts.meeting_prep_prompt import SYSTEM_PROMPT, build_meeting_prep_prompt
from app.schemas.agent_io import PrepBriefResult


class MeetingPrepAgent(BaseAgent):
    name = "MeetingPrepAgent"

    def run(
        self,
        event: CalendarEvent,
        sources_text: str,
        source_ids: list[str],
        workflow: str = "meeting_prep",
    ) -> PrepBriefResult:
        preferences = MemoryAgent(self.db, self.user).render_preferences()
        event_type = event.event_type.value if event.event_type else "general_meeting"
        prompt = build_meeting_prep_prompt(event.title, event_type, sources_text, preferences)

        return self._call_llm(
            workflow=workflow,
            system=SYSTEM_PROMPT,
            user_prompt=prompt,
            response_model=PrepBriefResult,
            source_ids=source_ids,
        )
