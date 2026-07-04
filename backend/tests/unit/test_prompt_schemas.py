import pytest
from pydantic import ValidationError

from app.schemas.agent_io import DraftResult, MeetingTypeResult, PrepBriefResult, TriageResult


def test_triage_result_round_trips():
    result = TriageResult(
        category="job_recruiter",
        priority="high",
        reason="Recruiter asking for availability",
        suggested_action="Reply with time slots",
        deadline=None,
        confidence=0.9,
        needs_human_review=True,
    )
    assert result.category.value == "job_recruiter"


def test_triage_result_rejects_confidence_out_of_range():
    with pytest.raises(ValidationError):
        TriageResult(
            category="urgent",
            priority="high",
            reason="x",
            suggested_action="y",
            confidence=1.5,
            needs_human_review=False,
        )


def test_meeting_type_result_rejects_unknown_event_type():
    with pytest.raises(ValidationError):
        MeetingTypeResult(
            event_type="not_a_real_type",
            reason="x",
            confidence=0.5,
            prep_needed=True,
        )


def test_prep_brief_result_defaults_lists():
    brief = PrepBriefResult(title="t", summary="s", meeting_context="c")
    assert brief.talking_points == []
    assert brief.checklist == []


def test_draft_result_requires_approval_by_default():
    draft = DraftResult(subject="s", body="b", tone="warm", reasoning_summary="r")
    assert draft.requires_approval is True
