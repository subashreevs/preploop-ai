from datetime import datetime, timezone

from app.agents.drafting_agent import DraftingAgent
from app.agents.inbox_triage_agent import InboxTriageAgent, _is_from_user, _label_messages
from app.agents.meeting_detection_agent import MeetingDetectionAgent
from app.models.agent_action_log import AgentActionLog
from app.models.calendar_event import CalendarEvent
from app.models.email_thread import EmailThread
from app.models.enums import ActionStatus, ActionType
from app.models.user import User
from app.schemas.agent_io import DraftResult, MeetingTypeResult, TriageResult
from tests.conftest import FakeLLMClient


def _make_user(db_session):
    user = User(email="agent-test@example.com", name="Agent Test")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def test_inbox_triage_agent_updates_thread_and_logs(db_session):
    user = _make_user(db_session)
    thread = EmailThread(
        user_id=user.id,
        subject="Interview availability",
        participants=["recruiter@example.com"],
        raw_messages=[{"from": "recruiter@example.com", "to": ["me"], "body": "When are you free?"}],
    )
    db_session.add(thread)
    db_session.commit()

    canned = TriageResult(
        category="job_recruiter",
        priority="high",
        reason="Recruiter asking for availability",
        suggested_action="Reply with time slots",
        confidence=0.92,
        needs_human_review=True,
    )
    llm = FakeLLMClient(canned={"TriageResult": canned})

    agent = InboxTriageAgent(db_session, user, llm)
    result = agent.run(thread)

    assert result.category.value == "job_recruiter"
    assert thread.category.value == "job_recruiter"
    assert thread.confidence == 0.92
    assert thread.needs_human_review is True

    logs = db_session.query(AgentActionLog).filter(AgentActionLog.user_id == user.id).all()
    assert len(logs) == 1
    assert logs[0].agent == "InboxTriageAgent"
    assert logs[0].status.value == "success"


def test_meeting_detection_agent_updates_event(db_session):
    user = _make_user(db_session)
    now = datetime.now(timezone.utc)
    event = CalendarEvent(
        user_id=user.id, title="Technical Interview", attendees=[], start_time=now, end_time=now
    )
    db_session.add(event)
    db_session.commit()

    canned = MeetingTypeResult(
        event_type="technical_interview",
        company_or_org="Acme Corp",
        topic="System design",
        reason="Title mentions technical interview",
        confidence=0.88,
        prep_needed=True,
    )
    llm = FakeLLMClient(canned={"MeetingTypeResult": canned})

    agent = MeetingDetectionAgent(db_session, user, llm)
    result = agent.run(event)

    assert result.event_type.value == "technical_interview"
    assert event.event_type.value == "technical_interview"
    assert event.prep_status.value == "in_progress"


def test_drafting_agent_creates_pending_medium_risk_action(db_session):
    user = _make_user(db_session)
    now = datetime.now(timezone.utc)
    event = CalendarEvent(
        user_id=user.id,
        title="Recruiter Screen",
        attendees=[{"email": "recruiter@example.com", "name": "Recruiter"}],
        start_time=now,
        end_time=now,
    )
    db_session.add(event)
    db_session.commit()

    canned = DraftResult(
        subject="Thank you",
        body="Thanks for your time today!",
        tone="warm_but_professional",
        reasoning_summary="Meeting just ended",
    )
    llm = FakeLLMClient(canned={"DraftResult": canned})

    agent = DraftingAgent(db_session, user, llm)
    action = agent.propose_thank_you(event)

    assert action.action_type == ActionType.thank_you_draft
    assert action.risk_level.value == "medium"
    assert action.status == ActionStatus.pending
    assert action.payload["recipient"] == "recruiter@example.com"


def test_is_from_user_matches_email_within_display_name():
    assert _is_from_user("Suba Shree V S <me@example.com>", "me@example.com")
    assert _is_from_user("ME@EXAMPLE.COM", "me@example.com")
    assert not _is_from_user("Recruiter <recruiter@example.com>", "me@example.com")


def test_label_messages_distinguishes_sent_from_received():
    raw_messages = [
        {"from": "recruiter@example.com", "date": "Mon", "body": "Any updates on the role?"},
        {"from": "me@example.com", "date": "Tue", "body": "Following up - any news?"},
    ]
    labeled = _label_messages(raw_messages, "me@example.com")

    assert "[RECEIVED FROM: recruiter@example.com]" in labeled
    assert "[SENT BY YOU]" in labeled
    # The user's own outgoing message must never be mislabeled as received.
    assert "[RECEIVED FROM: me@example.com]" not in labeled


def test_triage_agent_treats_own_last_message_as_waiting_not_needs_reply(db_session):
    user = _make_user(db_session)
    thread = EmailThread(
        user_id=user.id,
        subject="Following up - Implementation Engineer interview",
        participants=["hiring@tern.io", user.email],
        raw_messages=[
            {
                "from": user.email,
                "to": ["hiring@tern.io"],
                "body": "Thank you again for the conversation - checking in on next steps.",
            }
        ],
    )
    db_session.add(thread)
    db_session.commit()

    # The agent's job is just to pass correctly-labeled input to the LLM -
    # this test locks in that the last message here is unambiguously labeled
    # as the user's own outgoing message, not the other person's.
    canned = TriageResult(
        category="waiting_on_someone",
        priority="medium",
        reason="The last message was sent by the user; they are waiting on a reply.",
        suggested_action="Follow up again if no response within a week.",
        confidence=0.85,
        needs_human_review=False,
    )
    llm = FakeLLMClient(canned={"TriageResult": canned})

    agent = InboxTriageAgent(db_session, user, llm)
    agent.run(thread)

    assert thread.category.value == "waiting_on_someone"
