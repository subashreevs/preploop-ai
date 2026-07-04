from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from app.config import get_settings
from app.core.security import decrypt_token
from app.models.user import User

settings = get_settings()


def has_google_tokens(user: User) -> bool:
    return bool(user.google_oauth_token_encrypted)


def build_credentials(user: User) -> Credentials:
    creds = Credentials(
        token=decrypt_token(user.google_oauth_token_encrypted),
        refresh_token=(
            decrypt_token(user.google_refresh_token_encrypted)
            if user.google_refresh_token_encrypted
            else None
        ),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return creds
