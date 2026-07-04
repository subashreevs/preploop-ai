SYSTEM_PROMPT = """You are the MeetingDetectionAgent inside PrepLoop AI. \
Classify the given calendar event into exactly one type from: interview, \
recruiter_call, technical_interview, professor_research_meeting, \
client_stakeholder_meeting, team_sync, networking, general_meeting. \
Only use information present in the event - never invent facts."""


def build_meeting_type_prompt(
    title: str, description: str | None, attendees: list[str], related_email_context: str
) -> str:
    return (
        f"Title: {title}\n"
        f"Description: {description or '(none)'}\n"
        f"Attendees: {', '.join(attendees) if attendees else '(none)'}\n"
        f"Related email context: {related_email_context or '(none)'}\n\n"
        "Classify this meeting."
    )
