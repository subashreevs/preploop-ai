from app.agents.base import BaseAgent
from app.models.calendar_event import CalendarEvent
from app.prompts.meeting_type_prompt import SYSTEM_PROMPT, build_meeting_type_prompt
from app.schemas.agent_io import MeetingTypeResult


class MeetingDetectionAgent(BaseAgent):
    name = "MeetingDetectionAgent"

    def run(self, event: CalendarEvent, workflow: str = "meeting_detection") -> MeetingTypeResult:
        attendee_names = [a.get("name") or a.get("email", "") for a in event.attendees]
        related_email_context = ""
        if event.related_thread_id:
            related_email_context = f"Related to email thread {event.related_thread_id}"

        prompt = build_meeting_type_prompt(
            event.title, event.description, attendee_names, related_email_context
        )

        result = self._call_llm(
            workflow=workflow,
            system=SYSTEM_PROMPT,
            user_prompt=prompt,
            response_model=MeetingTypeResult,
            source_ids=[str(event.id)],
        )

        event.event_type = result.event_type
        if result.prep_needed and event.prep_status.value == "not_started":
            event.prep_status = "in_progress"
        self.db.commit()
        self.db.refresh(event)
        return result
