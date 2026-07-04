from app.models.calendar_event import CalendarEvent
from app.models.email_thread import EmailThread
from app.models.enums import ActionStatus, ActionType, RiskLevel
from app.models.proposed_action import ProposedAction
from app.models.user import User
from datetime import datetime, timezone


def test_create_user(db_session):
    user = User(email="test@example.com", name="Test User")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    assert user.id is not None
    assert user.is_demo is True


def test_email_thread_requires_user_fk(db_session):
    user = User(email="test2@example.com", name="Test User 2")
    db_session.add(user)
    db_session.commit()

    thread = EmailThread(user_id=user.id, subject="Hello", participants=["a@b.com"])
    db_session.add(thread)
    db_session.commit()
    db_session.refresh(thread)
    assert thread.category is None
    assert thread.needs_human_review is False


def test_proposed_action_status_defaults_to_pending(db_session):
    user = User(email="test3@example.com", name="Test User 3")
    db_session.add(user)
    db_session.commit()

    action = ProposedAction(
        user_id=user.id,
        action_type=ActionType.thank_you_draft,
        risk_level=RiskLevel.medium,
    )
    db_session.add(action)
    db_session.commit()
    db_session.refresh(action)
    assert action.status == ActionStatus.pending


def test_calendar_event_start_end_times(db_session):
    user = User(email="test4@example.com", name="Test User 4")
    db_session.add(user)
    db_session.commit()

    now = datetime.now(timezone.utc)
    event = CalendarEvent(
        user_id=user.id,
        title="Sync",
        attendees=[],
        start_time=now,
        end_time=now,
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    assert event.prep_status.value == "not_started"
