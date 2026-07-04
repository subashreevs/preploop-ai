from datetime import date, timedelta

# Default follow-up delay rules (business days) by meeting/thread type, per the
# spec's Flow 7 - overridable via the "followup_delay_days" user preference.
DEFAULT_DELAY_BUSINESS_DAYS: dict[str, int] = {
    "recruiter_interview": 6,
    "recruiter_call": 6,
    "interview": 6,
    "technical_interview": 6,
    "professor_research": 10,
    "professor_research_meeting": 10,
    "networking": 7,
    "client_project": 3,
    "client_stakeholder_meeting": 3,
}

DEFAULT_FALLBACK_DAYS = 5


def add_business_days(start: date, business_days: int) -> date:
    current = start
    added = 0
    while added < business_days:
        current += timedelta(days=1)
        if current.weekday() < 5:  # Mon-Fri
            added += 1
    return current


def calculate_followup_due_date(
    meeting_type: str | None,
    from_date: date,
    overrides: dict[str, int] | None = None,
) -> date:
    delays = {**DEFAULT_DELAY_BUSINESS_DAYS, **(overrides or {})}
    business_days = delays.get(meeting_type or "", DEFAULT_FALLBACK_DAYS)
    return add_business_days(from_date, business_days)
