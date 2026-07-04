"""Removes demo/seed rows once a user connects a real Google account.

Deletion order matters - child rows (proposed_actions, prep_briefs,
followups) that reference seeded threads/events via foreign key must go
before the parent rows (email_threads, calendar_events) themselves.
"""
from sqlalchemy.orm import Session

from app.models.calendar_event import CalendarEvent
from app.models.email_thread import EmailThread
from app.models.followup import Followup
from app.models.knowledge_document import KnowledgeDocument
from app.models.prep_brief import PrepBrief
from app.models.proposed_action import ProposedAction
from app.models.user import User


def purge_demo_data(db: Session, user: User) -> dict:
    seed_thread_ids = [
        t.id
        for t in db.query(EmailThread.id)
        .filter(EmailThread.user_id == user.id, EmailThread.seed_key.is_not(None))
        .all()
    ]
    seed_event_ids = [
        e.id
        for e in db.query(CalendarEvent.id)
        .filter(CalendarEvent.user_id == user.id, CalendarEvent.seed_key.is_not(None))
        .all()
    ]

    if seed_event_ids or seed_thread_ids:
        db.query(ProposedAction).filter(
            ProposedAction.user_id == user.id,
            (ProposedAction.related_event_id.in_(seed_event_ids))
            | (ProposedAction.related_thread_id.in_(seed_thread_ids)),
        ).delete(synchronize_session=False)

    if seed_event_ids:
        db.query(PrepBrief).filter(
            PrepBrief.user_id == user.id, PrepBrief.event_id.in_(seed_event_ids)
        ).delete(synchronize_session=False)

    db.query(Followup).filter(
        Followup.user_id == user.id, Followup.seed_key.is_not(None)
    ).delete(synchronize_session=False)

    counts = {
        "calendar_events": db.query(CalendarEvent)
        .filter(CalendarEvent.user_id == user.id, CalendarEvent.seed_key.is_not(None))
        .delete(synchronize_session=False),
        "email_threads": db.query(EmailThread)
        .filter(EmailThread.user_id == user.id, EmailThread.seed_key.is_not(None))
        .delete(synchronize_session=False),
        "knowledge_documents": db.query(KnowledgeDocument)
        .filter(KnowledgeDocument.user_id == user.id, KnowledgeDocument.seed_key.is_not(None))
        .delete(synchronize_session=False),
    }
    db.commit()
    return counts
