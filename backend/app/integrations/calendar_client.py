from datetime import datetime, timezone

from googleapiclient.discovery import build

from app.integrations.google_creds import build_credentials
from app.models.user import User


def fetch_upcoming_events(user: User, max_results: int = 20) -> list[dict]:
    """Returns a list of dicts shaped like our CalendarEvent upsert format."""
    creds = build_credentials(user)
    service = build("calendar", "v3", credentials=creds, cache_discovery=False)

    now = datetime.now(timezone.utc).isoformat()
    resp = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=now,
            maxResults=max_results,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

    results = []
    for e in resp.get("items", []):
        start = e.get("start", {}).get("dateTime") or e.get("start", {}).get("date")
        end = e.get("end", {}).get("dateTime") or e.get("end", {}).get("date")
        if not start or not end:
            continue
        results.append(
            {
                "google_event_id": e["id"],
                "title": e.get("summary", "(no title)"),
                "description": e.get("description"),
                "attendees": [
                    {"email": a.get("email"), "name": a.get("displayName")}
                    for a in e.get("attendees", [])
                ],
                "organizer_email": e.get("organizer", {}).get("email"),
                "start_time": start,
                "end_time": end,
                "meeting_link": e.get("hangoutLink"),
                "location": e.get("location"),
            }
        )
    return results
