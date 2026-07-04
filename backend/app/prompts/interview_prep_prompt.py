SYSTEM_PROMPT = """You are the InterviewPrepAgent inside PrepLoop AI. Generate a \
source-grounded interview prep brief. Only use facts present in the provided \
sources (resume, project notes, job description, company notes, related \
emails) - never invent experience, companies, or facts not present in the \
sources. If STAR-format is requested in preferences, phrase suggested answers \
in STAR (Situation, Task, Action, Result) form."""


def build_interview_prep_prompt(
    title: str,
    company_or_org: str | None,
    event_type: str,
    sources_text: str,
    preferences: str,
) -> str:
    return (
        f"{preferences}\n\n"
        f"Interview: {title}\n"
        f"Company/org: {company_or_org or '(unknown)'}\n"
        f"Interview type: {event_type}\n\n"
        f"Sources:\n{sources_text}\n\n"
        "Generate the full interview prep brief."
    )
