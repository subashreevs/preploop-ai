import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.models.user_preference import UserPreference
from app.schemas.preference import UserPreferenceIn, UserPreferenceOut, UserPreferenceUpdateIn

router = APIRouter(prefix="/preferences", tags=["preferences"])


@router.get("", response_model=list[UserPreferenceOut])
def list_preferences(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    prefs = db.scalars(
        select(UserPreference).where(UserPreference.user_id == user.id).order_by(UserPreference.key)
    ).all()
    return prefs


@router.post("", response_model=UserPreferenceOut, status_code=201)
def create_preference(
    payload: UserPreferenceIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    pref = UserPreference(user_id=user.id, key=payload.key, value=payload.value)
    db.add(pref)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=f"Preference '{payload.key}' already exists")
    db.refresh(pref)
    return pref


@router.put("/{preference_id}", response_model=UserPreferenceOut)
def update_preference(
    preference_id: uuid.UUID,
    payload: UserPreferenceUpdateIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    pref = db.get(UserPreference, preference_id)
    if pref is None or pref.user_id != user.id:
        raise HTTPException(status_code=404, detail="Preference not found")
    pref.value = payload.value
    db.commit()
    db.refresh(pref)
    return pref


@router.delete("/{preference_id}", status_code=204)
def delete_preference(
    preference_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    pref = db.get(UserPreference, preference_id)
    if pref is None or pref.user_id != user.id:
        raise HTTPException(status_code=404, detail="Preference not found")
    db.delete(pref)
    db.commit()
