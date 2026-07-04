from datetime import datetime, timezone

from app.api.deps import get_llm_client
from app.main import app
from app.models.calendar_event import CalendarEvent
from app.schemas.agent_io import DraftResult
from tests.conftest import FakeLLMClient


def _seed_demo_user_and_event(db_session):
    from app.api.deps import DEMO_USER_EMAIL
    from app.models.user import User

    user = db_session.query(User).filter(User.email == DEMO_USER_EMAIL).first()
    if user is None:
        user = User(email=DEMO_USER_EMAIL, name="Demo User", is_demo=True)
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

    now = datetime.now(timezone.utc)
    event = CalendarEvent(
        user_id=user.id,
        title="Recruiter Screen",
        attendees=[{"email": "recruiter@example.com"}],
        start_time=now,
        end_time=now,
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return user, event


def test_propose_thank_you_creates_pending_action_and_approval_flow(client, db_session):
    _, event = _seed_demo_user_and_event(db_session)

    canned = DraftResult(
        subject="Thank you",
        body="Thanks for the chat!",
        tone="warm_but_professional",
        reasoning_summary="Meeting ended",
    )
    app.dependency_overrides[get_llm_client] = lambda: FakeLLMClient(
        canned={"DraftResult": canned}
    )

    resp = client.post("/actions/propose-thank-you", json={"event_id": str(event.id)})
    assert resp.status_code == 200
    action = resp.json()
    assert action["status"] == "pending"
    assert action["risk_level"] == "medium"

    action_id = action["id"]

    # High/medium risk actions must go through approve before execute succeeds.
    exec_before_approve = client.post(f"/actions/{action_id}/execute")
    assert exec_before_approve.status_code == 409

    approve_resp = client.post(f"/actions/{action_id}/approve")
    assert approve_resp.status_code == 200
    assert approve_resp.json()["status"] == "approved"

    execute_resp = client.post(f"/actions/{action_id}/execute")
    assert execute_resp.status_code == 200
    assert execute_resp.json()["status"] == "executed"

    del app.dependency_overrides[get_llm_client]
