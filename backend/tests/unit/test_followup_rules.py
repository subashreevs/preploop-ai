from datetime import date

from app.services.followup_rules import add_business_days, calculate_followup_due_date


def test_add_business_days_skips_weekend():
    # Friday 2026-07-03 (a Friday) + 1 business day should land on Monday.
    friday = date(2026, 7, 3)
    assert friday.weekday() == 4
    result = add_business_days(friday, 1)
    assert result == date(2026, 7, 6)
    assert result.weekday() == 0


def test_recruiter_interview_default_delay():
    monday = date(2026, 7, 6)
    due = calculate_followup_due_date("recruiter_interview", monday)
    # 6 business days from Monday 7/6 -> Tuesday 7/14
    assert due == date(2026, 7, 14)


def test_unknown_meeting_type_falls_back_to_default():
    monday = date(2026, 7, 6)
    due = calculate_followup_due_date("some_unknown_type", monday)
    assert due == add_business_days(monday, 5)


def test_override_takes_precedence_over_default():
    monday = date(2026, 7, 6)
    due = calculate_followup_due_date(
        "networking", monday, overrides={"networking": 2}
    )
    assert due == add_business_days(monday, 2)
