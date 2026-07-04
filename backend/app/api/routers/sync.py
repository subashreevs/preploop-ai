from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.integrations.google_creds import has_google_tokens
from app.models.user import User
from app.services.demo_data_loader import load_demo_data
from app.services.live_sync import sync_calendar_events, sync_gmail_threads

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post("/gmail")
def sync_gmail(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if has_google_tokens(user):
        count = sync_gmail_threads(db, user)
        return {"mode": "live", "email_threads": count}
    summary = load_demo_data(db, user, only=("emails",))
    return {"mode": "demo", **summary}


@router.post("/calendar")
def sync_calendar(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if has_google_tokens(user):
        count = sync_calendar_events(db, user)
        return {"mode": "live", "calendar_events": count}
    summary = load_demo_data(db, user, only=("calendar_events",))
    return {"mode": "demo", **summary}


@router.post("/all")
def sync_all(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if has_google_tokens(user):
        emails = sync_gmail_threads(db, user)
        events = sync_calendar_events(db, user)
        return {"mode": "live", "email_threads": emails, "calendar_events": events}
    summary = load_demo_data(db, user)
    return {"mode": "demo", **summary}
