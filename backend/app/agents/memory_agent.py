from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.user_preference import UserPreference


class MemoryAgent:
    """Loads user preferences and renders them into prompt-injectable text.

    Not a BaseAgent subclass - it never calls the LLM itself, just reads from
    the DB, so there's nothing to log.
    """

    name = "MemoryAgent"

    def __init__(self, db: Session, user: User):
        self.db = db
        self.user = user

    def render_preferences(self) -> str:
        prefs = self.db.scalars(
            select(UserPreference).where(UserPreference.user_id == self.user.id)
        ).all()
        if not prefs:
            return "No stored user preferences."
        lines = [f"- {p.key}: {p.value}" for p in prefs]
        return "User preferences:\n" + "\n".join(lines)
