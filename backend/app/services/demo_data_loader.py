"""Idempotent loader for demo/seed data.

Every seed record carries a stable `seed_key` so re-running this loader never
duplicates rows - it upserts by (user_id, seed_key). This lets the loader be
invoked from three places: automatically on backend startup when DEMO_MODE is
on and no demo user exists yet, from `POST /sync/*` in demo mode, and via the
`python -m app.services.demo_data_loader` CLI entrypoint (`make seed`).
"""
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.api.deps import DEMO_USER_EMAIL, DEMO_USER_NAME
from app.db.session import SessionLocal
from app.models.calendar_event import CalendarEvent
from app.models.email_thread import EmailThread
from app.models.followup import Followup
from app.models.knowledge_document import KnowledgeDocument
from app.models.user import User
from app.models.user_preference import UserPreference

SEED_DIR = Path(__file__).resolve().parent.parent.parent / "seed"


def _load_json(name: str) -> list[dict]:
    with open(SEED_DIR / name, encoding="utf-8") as f:
        return json.load(f)


def _get_or_create_demo_user(db: Session) -> User:
    user = db.query(User).filter(User.email == DEMO_USER_EMAIL).first()
    if user is None:
        user = User(email=DEMO_USER_EMAIL, name=DEMO_USER_NAME, is_demo=True)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def _load_email_threads(db: Session, user: User) -> dict[str, EmailThread]:
    threads_by_key: dict[str, EmailThread] = {}
    for record in _load_json("emails.json"):
        seed_key = record["seed_key"]
        thread = (
            db.query(EmailThread)
            .filter(EmailThread.user_id == user.id, EmailThread.seed_key == seed_key)
            .first()
        )
        if thread is None:
            thread = EmailThread(user_id=user.id, seed_key=seed_key)
            db.add(thread)

        now = datetime.now(timezone.utc)
        last_message_at = now - timedelta(days=record["days_ago"])
        deadline = None
        if record.get("deadline_days_from_now") is not None:
            deadline = date.today() + timedelta(days=record["deadline_days_from_now"])

        raw_messages = [
            {
                "from": m["from"],
                "to": m["to"],
                "date": (now - timedelta(days=m["date_offset_days_ago"])).isoformat(),
                "body": m["body"],
            }
            for m in record["raw_messages"]
        ]

        thread.subject = record["subject"]
        thread.snippet = record.get("snippet")
        thread.participants = record["participants"]
        thread.last_message_at = last_message_at
        thread.raw_messages = raw_messages
        thread.category = record.get("category")
        thread.priority = record.get("priority")
        thread.suggested_action = record.get("suggested_action")
        thread.deadline = deadline
        thread.confidence = record.get("confidence")
        thread.needs_human_review = record.get("needs_human_review", False)

        threads_by_key[seed_key] = thread

    db.commit()
    for thread in threads_by_key.values():
        db.refresh(thread)
    return threads_by_key


def _load_knowledge_documents(db: Session, user: User) -> dict[str, KnowledgeDocument]:
    docs_by_key: dict[str, KnowledgeDocument] = {}
    for record in _load_json("knowledge_documents.json"):
        seed_key = record["seed_key"]
        doc = (
            db.query(KnowledgeDocument)
            .filter(KnowledgeDocument.user_id == user.id, KnowledgeDocument.seed_key == seed_key)
            .first()
        )
        if doc is None:
            doc = KnowledgeDocument(user_id=user.id, seed_key=seed_key)
            db.add(doc)

        doc.doc_type = record["doc_type"]
        doc.title = record["title"]
        doc.content = record["content"]
        doc.doc_metadata = record.get("doc_metadata", {})
        # Embeddings are populated in Phase 4 once real RAG retrieval is wired up.

        docs_by_key[seed_key] = doc

    db.commit()
    for doc in docs_by_key.values():
        db.refresh(doc)
    return docs_by_key


def _load_calendar_events(
    db: Session,
    user: User,
    threads_by_key: dict[str, EmailThread],
    docs_by_key: dict[str, KnowledgeDocument],
) -> dict[str, CalendarEvent]:
    events_by_key: dict[str, CalendarEvent] = {}
    for record in _load_json("calendar_events.json"):
        seed_key = record["seed_key"]
        event = (
            db.query(CalendarEvent)
            .filter(CalendarEvent.user_id == user.id, CalendarEvent.seed_key == seed_key)
            .first()
        )
        if event is None:
            event = CalendarEvent(user_id=user.id, seed_key=seed_key)
            db.add(event)

        start_time = datetime.now(timezone.utc).replace(
            hour=record["start_hour"], minute=0, second=0, microsecond=0
        ) + timedelta(days=record["start_offset_days"])
        end_time = start_time + timedelta(minutes=record["duration_minutes"])

        related_thread = threads_by_key.get(record.get("related_thread_seed_key"))
        related_doc_ids = [
            str(docs_by_key[key].id)
            for key in record.get("related_doc_seed_keys", [])
            if key in docs_by_key
        ]

        event.title = record["title"]
        event.description = record.get("description")
        event.attendees = record["attendees"]
        event.organizer_email = record.get("organizer_email")
        event.start_time = start_time
        event.end_time = end_time
        event.meeting_link = record.get("meeting_link")
        event.location = record.get("location")
        event.event_type = record.get("event_type")
        event.related_thread_id = related_thread.id if related_thread else None
        event.related_doc_ids = related_doc_ids

        events_by_key[seed_key] = event

    db.commit()
    for event in events_by_key.values():
        db.refresh(event)
    return events_by_key


def _load_followups(
    db: Session,
    user: User,
    threads_by_key: dict[str, EmailThread],
    events_by_key: dict[str, CalendarEvent],
) -> dict[str, Followup]:
    followups_by_key: dict[str, Followup] = {}
    for record in _load_json("followups.json"):
        seed_key = record["seed_key"]
        followup = (
            db.query(Followup)
            .filter(Followup.user_id == user.id, Followup.seed_key == seed_key)
            .first()
        )
        if followup is None:
            followup = Followup(user_id=user.id, seed_key=seed_key)
            db.add(followup)

        thread = threads_by_key.get(record.get("thread_seed_key"))
        event = events_by_key.get(record.get("event_seed_key"))

        if "due_date_days_ago" in record:
            due_date = date.today() - timedelta(days=record["due_date_days_ago"])
        else:
            due_date = date.today() + timedelta(days=record["due_date_days_from_now"])

        followup.thread_id = thread.id if thread else None
        followup.event_id = event.id if event else None
        followup.meeting_type = record["meeting_type"]
        followup.state = record["state"]
        followup.due_date = due_date

        followups_by_key[seed_key] = followup

    db.commit()
    for followup in followups_by_key.values():
        db.refresh(followup)
    return followups_by_key


def _load_preferences(db: Session, user: User) -> None:
    for record in _load_json("preferences.json"):
        pref = (
            db.query(UserPreference)
            .filter(UserPreference.user_id == user.id, UserPreference.key == record["key"])
            .first()
        )
        if pref is None:
            pref = UserPreference(user_id=user.id, key=record["key"])
            db.add(pref)
        pref.value = record["value"]
    db.commit()


def load_demo_data(db: Session, user: User, only: tuple[str, ...] | None = None) -> dict:
    """Idempotently (re)load demo seed data for the given user.

    `only` restricts which categories are (re)loaded - e.g. ("emails",) for
    /sync/gmail or ("calendar_events",) for /sync/calendar. Defaults to all.
    """
    sections = only or (
        "emails",
        "calendar_events",
        "knowledge_documents",
        "followups",
        "preferences",
    )
    summary = {}

    threads_by_key: dict[str, EmailThread] = {}
    docs_by_key: dict[str, KnowledgeDocument] = {}
    events_by_key: dict[str, CalendarEvent] = {}

    if "emails" in sections:
        threads_by_key = _load_email_threads(db, user)
        summary["email_threads"] = len(threads_by_key)

    if "knowledge_documents" in sections:
        docs_by_key = _load_knowledge_documents(db, user)
        summary["knowledge_documents"] = len(docs_by_key)

    if "calendar_events" in sections:
        # Calendar events reference threads/docs by seed_key; look up any that
        # weren't loaded in this call so cross-references still resolve.
        if not threads_by_key:
            threads_by_key = {
                t.seed_key: t
                for t in db.query(EmailThread).filter(EmailThread.user_id == user.id).all()
                if t.seed_key
            }
        if not docs_by_key:
            docs_by_key = {
                d.seed_key: d
                for d in db.query(KnowledgeDocument).filter(KnowledgeDocument.user_id == user.id).all()
                if d.seed_key
            }
        events_by_key = _load_calendar_events(db, user, threads_by_key, docs_by_key)
        summary["calendar_events"] = len(events_by_key)

    if "followups" in sections:
        if not threads_by_key:
            threads_by_key = {
                t.seed_key: t
                for t in db.query(EmailThread).filter(EmailThread.user_id == user.id).all()
                if t.seed_key
            }
        if not events_by_key:
            events_by_key = {
                e.seed_key: e
                for e in db.query(CalendarEvent).filter(CalendarEvent.user_id == user.id).all()
                if e.seed_key
            }
        followups_by_key = _load_followups(db, user, threads_by_key, events_by_key)
        summary["followups"] = len(followups_by_key)

    if "preferences" in sections:
        _load_preferences(db, user)
        summary["preferences"] = "loaded"

    return summary


def main() -> None:
    db = SessionLocal()
    try:
        user = _get_or_create_demo_user(db)
        summary = load_demo_data(db, user)
        print(f"Seeded demo data for {user.email}: {summary}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
