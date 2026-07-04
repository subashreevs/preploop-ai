from datetime import datetime, timezone

from app.agents.graphs.inbox_triage_graph import build_inbox_triage_graph
from app.agents.graphs.meeting_prep_graph import build_meeting_prep_graph
from app.models.calendar_event import CalendarEvent
from app.models.email_thread import EmailThread
from app.models.user import User
from app.schemas.agent_io import MeetingTypeResult, PrepBriefResult, TriageResult
from tests.conftest import FakeLLMClient


def _make_user(db_session):
    user = User(email="graph-test@example.com", name="Graph Test")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def test_inbox_triage_graph_flags_review_when_needed(db_session):
    user = _make_user(db_session)
    thread = EmailThread(user_id=user.id, subject="Urgent", participants=["a@b.com"], raw_messages=[])
    db_session.add(thread)
    db_session.commit()

    canned = TriageResult(
        category="urgent",
        priority="high",
        reason="Deadline tomorrow",
        suggested_action="Respond now",
        confidence=0.6,
        needs_human_review=True,
    )
    llm = FakeLLMClient(canned={"TriageResult": canned})

    graph = build_inbox_triage_graph()
    final_state = graph.invoke({"db": db_session, "user": user, "llm": llm, "thread": thread})

    assert final_state["review_flagged"] is True


def test_inbox_triage_graph_auto_files_when_not_flagged(db_session):
    user = _make_user(db_session)
    thread = EmailThread(user_id=user.id, subject="Newsletter", participants=["a@b.com"], raw_messages=[])
    db_session.add(thread)
    db_session.commit()

    canned = TriageResult(
        category="fyi_only",
        priority="low",
        reason="Newsletter",
        suggested_action="No action needed",
        confidence=0.97,
        needs_human_review=False,
    )
    llm = FakeLLMClient(canned={"TriageResult": canned})

    graph = build_inbox_triage_graph()
    final_state = graph.invoke({"db": db_session, "user": user, "llm": llm, "thread": thread})

    assert final_state["review_flagged"] is False


def test_meeting_prep_graph_routes_interview_to_interview_prep(db_session):
    user = _make_user(db_session)
    now = datetime.now(timezone.utc)
    event = CalendarEvent(
        user_id=user.id, title="Onsite Interview", attendees=[], start_time=now, end_time=now
    )
    db_session.add(event)
    db_session.commit()

    llm = FakeLLMClient(
        canned={
            "MeetingTypeResult": MeetingTypeResult(
                event_type="interview",
                company_or_org="Acme",
                topic="Onsite",
                reason="Title says interview",
                confidence=0.9,
                prep_needed=True,
            ),
            "PrepBriefResult": PrepBriefResult(
                title="Onsite Interview Prep",
                summary="Prep for onsite",
                meeting_context="Interview at Acme",
            ),
        }
    )

    graph = build_meeting_prep_graph()
    final_state = graph.invoke({"db": db_session, "user": user, "llm": llm, "event": event})

    assert final_state["brief"].title == "Onsite Interview Prep"
    assert "MeetingTypeResult" in llm.calls
    assert "PrepBriefResult" in llm.calls
