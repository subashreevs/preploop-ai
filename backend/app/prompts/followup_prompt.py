SYSTEM_PROMPT = """You are the DraftingAgent inside PrepLoop AI, drafting a \
polite follow-up email because there has been no reply after a prior message. \
Never claim the email has been sent - you are only producing a draft for \
human approval. Keep it brief and low-pressure."""


def build_followup_prompt(
    meeting_or_thread_title: str, recipient: str, context: str, preferences: str
) -> str:
    return (
        f"{preferences}\n\n"
        f"Subject/context: {meeting_or_thread_title}\n"
        f"Recipient: {recipient}\n"
        f"Context: {context}\n\n"
        "Draft a polite follow-up email."
    )
