from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routers import (
    actions,
    auth,
    dashboard,
    emails,
    followups,
    logs,
    meetings,
    prep_briefs,
    preferences,
    sync,
)
from app.config import get_settings
from app.core.logging import configure_logging
from app.db.session import SessionLocal
from app.services.demo_data_loader import _get_or_create_demo_user, load_demo_data

configure_logging()

app = FastAPI(title="PrepLoop AI", version="0.1.0")


@app.on_event("startup")
def seed_demo_data_on_startup() -> None:
    settings = get_settings()
    if settings.environment == "test":
        return
    db = SessionLocal()
    try:
        user = _get_or_create_demo_user(db)
        # Once the user has connected a real Google account, don't overwrite
        # their live data with demo seed data on every restart.
        if user.is_demo:
            load_demo_data(db, user)
    finally:
        db.close()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(sync.router)
app.include_router(dashboard.router)
app.include_router(emails.router)
app.include_router(meetings.router)
app.include_router(prep_briefs.router)
app.include_router(actions.router)
app.include_router(followups.router)
app.include_router(preferences.router)
app.include_router(logs.router)


@app.exception_handler(RuntimeError)
async def openai_not_configured_handler(request: Request, exc: RuntimeError):
    # LLMClient raises RuntimeError specifically when OPENAI_API_KEY is unset -
    # surface that as a clean 503 instead of an opaque 500 + stack trace.
    if "OPENAI_API_KEY" in str(exc):
        return JSONResponse(status_code=503, content={"detail": str(exc)})
    raise exc


@app.get("/health")
def health():
    return {"status": "ok"}
