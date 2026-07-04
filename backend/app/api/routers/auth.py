from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.config import Settings, get_settings
from app.core.security import encrypt_token
from app.integrations.oauth import (
    build_authorization_url,
    exchange_code_for_credentials,
    verify_and_consume_state,
)
from app.models.user import User
from app.schemas.common import MeOut
from app.services.demo_cleanup import purge_demo_data

router = APIRouter(tags=["auth"])

FRONTEND_URL = "http://localhost:3000"


@router.get("/auth/google/login")
def google_login(settings: Settings = Depends(get_settings)):
    if not settings.google_oauth_configured:
        return {
            "demo_mode": True,
            "message": "Google OAuth is not configured. Running in demo mode with seeded data.",
        }
    return RedirectResponse(build_authorization_url())


@router.get("/auth/google/callback")
def google_callback(
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if error:
        raise HTTPException(status_code=400, detail=f"Google OAuth error: {error}")
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state in OAuth callback")
    code_verifier = verify_and_consume_state(state)
    if code_verifier is None:
        raise HTTPException(status_code=400, detail="Invalid or expired OAuth state")

    credentials = exchange_code_for_credentials(code, code_verifier)

    user.google_oauth_token_encrypted = encrypt_token(credentials.token)
    if credentials.refresh_token:
        user.google_refresh_token_encrypted = encrypt_token(credentials.refresh_token)
    user.is_demo = False
    db.commit()

    # Now that a real account is connected, fake seeded emails/meetings/docs
    # would otherwise sit alongside your real data - remove them.
    purge_demo_data(db, user)

    return RedirectResponse(f"{FRONTEND_URL}/dashboard?google_connected=true")


@router.post("/auth/logout")
def logout(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    user.google_oauth_token_encrypted = None
    user.google_refresh_token_encrypted = None
    user.is_demo = True
    db.commit()
    return {"message": "Disconnected Google account - back to demo mode."}


@router.get("/me", response_model=MeOut)
def me(user: User = Depends(get_current_user)):
    return MeOut(
        id=user.id,
        email=user.email,
        name=user.name,
        is_demo=user.is_demo,
        created_at=user.created_at,
        demo_mode=user.is_demo,
    )
