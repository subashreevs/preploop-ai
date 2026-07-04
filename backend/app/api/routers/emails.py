import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.graphs.inbox_triage_graph import build_inbox_triage_graph
from app.api.deps import get_current_user, get_db, get_llm_client
from app.llm.client import LLMClient
from app.models.email_thread import EmailThread
from app.models.user import User
from app.schemas.email import EmailThreadDetailOut, EmailThreadOut

router = APIRouter(prefix="/emails", tags=["emails"])


def _get_owned_thread(db: Session, thread_id: uuid.UUID, user: User) -> EmailThread:
    thread = db.get(EmailThread, thread_id)
    if thread is None or thread.user_id != user.id:
        raise HTTPException(status_code=404, detail="Thread not found")
    return thread


@router.get("", response_model=list[EmailThreadOut])
def list_emails(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    threads = db.scalars(
        select(EmailThread)
        .where(EmailThread.user_id == user.id)
        .order_by(EmailThread.last_message_at.desc().nulls_last())
    ).all()
    return threads


@router.get("/{thread_id}", response_model=EmailThreadDetailOut)
def get_email(
    thread_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return _get_owned_thread(db, thread_id, user)


@router.post("/{thread_id}/triage", response_model=EmailThreadDetailOut)
def triage_email(
    thread_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    llm: LLMClient = Depends(get_llm_client),
):
    thread = _get_owned_thread(db, thread_id, user)
    graph = build_inbox_triage_graph()
    graph.invoke({"db": db, "user": user, "llm": llm, "thread": thread})
    db.refresh(thread)
    return thread


@router.post("/triage-batch")
def triage_batch(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    llm: LLMClient = Depends(get_llm_client),
):
    threads = db.scalars(
        select(EmailThread).where(EmailThread.user_id == user.id)
    ).all()
    graph = build_inbox_triage_graph()
    triaged = 0
    failed = 0
    for thread in threads:
        try:
            graph.invoke({"db": db, "user": user, "llm": llm, "thread": thread})
            triaged += 1
        except Exception:
            failed += 1
    return {"triaged": triaged, "failed": failed, "total": len(threads)}
