from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.session import get_db as _get_db
from app.llm.client import LLMClient
from app.models.user import User

DEMO_USER_EMAIL = "demo@preploop.ai"
DEMO_USER_NAME = "Demo User"


def get_db() -> Generator[Session, None, None]:
    yield from _get_db()


def get_current_user(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> User:
    """Demo-mode-aware current user resolver.

    Real OAuth session/JWT lookup is added in Phase 5; until then (and whenever
    DEMO_MODE is on) every request resolves to a single seeded demo user.
    """
    user = db.query(User).filter(User.email == DEMO_USER_EMAIL).first()
    if user is None:
        user = User(email=DEMO_USER_EMAIL, name=DEMO_USER_NAME, is_demo=True)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def get_llm_client() -> LLMClient:
    """Overridden in tests with a fake client that returns canned structured
    responses instead of calling the real OpenAI API."""
    return LLMClient()
