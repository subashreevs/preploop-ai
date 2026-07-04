from sqlalchemy.orm import Session

from app.models.user import User
from app.models.user_preference import UserPreference


def get_preference_value(db: Session, user: User, key: str) -> dict | None:
    pref = (
        db.query(UserPreference)
        .filter(UserPreference.user_id == user.id, UserPreference.key == key)
        .first()
    )
    return pref.value if pref else None


def get_followup_delay_overrides(db: Session, user: User) -> dict[str, int]:
    value = get_preference_value(db, user, "followup_delay_days")
    if not isinstance(value, dict):
        return {}
    return {k: v for k, v in value.items() if isinstance(v, int)}
