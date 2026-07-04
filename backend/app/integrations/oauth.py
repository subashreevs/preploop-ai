"""Google OAuth2 login flow (read-only Gmail + Calendar scopes).

Uses the "authorization code" flow with PKCE: we redirect the user to
Google's consent screen, Google redirects back to our /auth/google/callback
with a `code`, and we exchange that code for access + refresh tokens.
"""
import secrets

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow

from app.config import get_settings

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
]

# In-memory CSRF-protection nonces, mapped to the PKCE code_verifier that was
# generated for that login attempt. Fine for a single-process personal/demo
# app; a multi-instance deployment would need these in Redis instead.
# The code_verifier must be replayed on token exchange - a fresh Flow object
# does not remember the one from the original /login request.
_pending_states: dict[str, str] = {}


def _build_flow() -> Flow:
    settings = get_settings()
    client_config = {
        "web": {
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [settings.google_redirect_uri],
        }
    }
    return Flow.from_client_config(
        client_config, scopes=SCOPES, redirect_uri=settings.google_redirect_uri
    )


def build_authorization_url() -> str:
    flow = _build_flow()
    state = secrets.token_urlsafe(16)
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        state=state,
    )
    _pending_states[state] = flow.code_verifier
    return auth_url


def verify_and_consume_state(state: str) -> str | None:
    """Returns the matching code_verifier if the state is valid, else None."""
    return _pending_states.pop(state, None)


def exchange_code_for_credentials(code: str, code_verifier: str) -> Credentials:
    flow = _build_flow()
    flow.code_verifier = code_verifier
    flow.fetch_token(code=code)
    return flow.credentials
