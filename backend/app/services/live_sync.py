"""Upserts real Gmail/Calendar data fetched via the Google APIs.

Mirrors demo_data_loader.py's upsert-by-natural-key pattern, but keys off
`gmail_thread_id` / `google_event_id` (the real Google-assigned ids) instead
of the seed-only `seed_key` column.
"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.integrations.calendar_client import fetch_upcoming_events
from app.integrations.gmail_client import fetch_recent_threads
from app.models.calendar_event import CalendarEvent
from app.models.email_thread import EmailThread
from app.models.user import User


def _parse_datetime(value: str) -> datetime:
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        dt = datetime.fromisoformat(value + "T00:00:00")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def sync_gmail_threads(db: Session, user: User) -> int:
    threads = fetch_recent_threads(user)
    count = 0
    for record in threads:
        thread = (
            db.query(EmailThread)
            .filter(
                EmailThread.user_id == user.id,
                EmailThread.gmail_thread_id == record["gmail_thread_id"],
            )
            .first()
        )
        if thread is None:
            thread = EmailThread(user_id=user.id, gmail_thread_id=record["gmail_thread_id"])
            db.add(thread)

        thread.subject = record["subject"]
        thread.snippet = record["snippet"]
        thread.participants = record["participants"]
        thread.raw_messages = record["raw_messages"]
        epoch_ms = record.get("last_message_at_epoch_ms")
        if epoch_ms:
            thread.last_message_at = datetime.fromtimestamp(epoch_ms / 1000, tz=timezone.utc)
        count += 1
    db.commit()
    return count


def sync_calendar_events(db: Session, user: User) -> int:
    events = fetch_upcoming_events(user)
    count = 0
    for record in events:
        event = (
            db.query(CalendarEvent)
            .filter(
                CalendarEvent.user_id == user.id,
                CalendarEvent.google_event_id == record["google_event_id"],
            )
            .first()
        )
        if event is None:
            event = CalendarEvent(user_id=user.id, google_event_id=record["google_event_id"])
            db.add(event)

        event.title = record["title"]
        event.description = record["description"]
        event.attendees = record["attendees"]
        event.organizer_email = record["organizer_email"]
        event.start_time = _parse_datetime(record["start_time"])
        event.end_time = _parse_datetime(record["end_time"])
        event.meeting_link = record["meeting_link"]
        event.location = record["location"]
        count += 1
    db.commit()
    return count
