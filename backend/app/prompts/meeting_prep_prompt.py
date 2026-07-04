SYSTEM_PROMPT = """You are the MeetingPrepAgent inside PrepLoop AI. Generate a \
source-grounded prep brief for a non-interview meeting. Only use facts present \
in the provided sources - never invent attendees, projects, or facts not \
present in the sources."""


def build_meeting_prep_prompt(
    title: str, event_type: str, sources_text: str, preferences: str
) -> str:
    return (
        f"{preferences}\n\n"
        f"Meeting: {title}\n"
        f"Meeting type: {event_type}\n\n"
        f"Sources:\n{sources_text}\n\n"
        "Generate the meeting prep brief: purpose, prior context, open "
        "questions, decisions needed, blockers, talking points, and a "
        "follow-up plan."
    )
