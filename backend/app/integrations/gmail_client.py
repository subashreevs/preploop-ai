from googleapiclient.discovery import build

from app.integrations.google_creds import build_credentials
from app.models.user import User


def _header_map(headers: list[dict]) -> dict[str, str]:
    return {h["name"]: h["value"] for h in headers}


def fetch_recent_threads(user: User, max_results: int = 15) -> list[dict]:
    """Returns a list of dicts shaped like our EmailThread upsert format.

    Uses message snippets rather than fully parsing MIME bodies - keeps this
    readonly integration simple while still giving the triage agent enough
    real content to work with.
    """
    creds = build_credentials(user)
    service = build("gmail", "v1", credentials=creds, cache_discovery=False)

    threads_resp = (
        service.users().threads().list(userId="me", maxResults=max_results).execute()
    )
    results = []
    for t in threads_resp.get("threads", []):
        full = (
            service.users()
            .threads()
            .get(
                userId="me",
                id=t["id"],
                format="metadata",
                metadataHeaders=["Subject", "From", "To", "Date"],
            )
            .execute()
        )
        messages = full.get("messages", [])
        if not messages:
            continue

        raw_messages = []
        participants: set[str] = set()
        for m in messages:
            headers = _header_map(m.get("payload", {}).get("headers", []))
            sender = headers.get("From", "")
            recipient = headers.get("To", "")
            participants.update(x for x in (sender, recipient) if x)
            raw_messages.append(
                {
                    "from": sender,
                    "to": [recipient] if recipient else [],
                    "date": headers.get("Date", ""),
                    "body": m.get("snippet", ""),
                }
            )

        last_message = messages[-1]
        last_headers = _header_map(last_message.get("payload", {}).get("headers", []))
        # internalDate is a Gmail-assigned epoch-ms timestamp, present on every
        # message regardless of format - far more reliable for sorting than
        # parsing the free-text "Date" header (which can be missing/malformed).
        internal_date_ms = last_message.get("internalDate")
        results.append(
            {
                "gmail_thread_id": t["id"],
                "subject": last_headers.get("Subject", "(no subject)"),
                "snippet": last_message.get("snippet", ""),
                "participants": list(participants),
                "raw_messages": raw_messages,
                "last_message_at_epoch_ms": int(internal_date_ms) if internal_date_ms else None,
            }
        )
    return results
