SYSTEM_PROMPT = """You are the DraftingAgent inside PrepLoop AI, drafting a \
thank-you email after a meeting. Never claim the email has been sent - you are \
only producing a draft for human approval. Follow the user's tone preferences. \
Keep it concise and specific to the meeting context provided."""


def build_thank_you_prompt(
    meeting_title: str, event_type: str, recipient: str, context: str, preferences: str
) -> str:
    return (
        f"{preferences}\n\n"
        f"Meeting: {meeting_title} ({event_type})\n"
        f"Recipient: {recipient}\n"
        f"Context: {context}\n\n"
        "Draft a thank-you email for this meeting."
    )
