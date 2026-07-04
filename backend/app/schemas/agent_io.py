"""Pydantic models used as OpenAI structured-output schemas for each agent.

These are internal to the agent layer (not API request/response models) -
they define exactly what the LLM is asked to return, and are validated
strictly against the model's JSON output.
"""
from datetime import date

from pydantic import BaseModel, Field

from app.models.enums import EmailCategory, EmailPriority, EventType


class TriageResult(BaseModel):
    category: EmailCategory
    priority: EmailPriority
    reason: str
    suggested_action: str
    deadline: date | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    needs_human_review: bool


class MeetingTypeResult(BaseModel):
    event_type: EventType
    company_or_org: str | None = None
    topic: str | None = None
    reason: str
    confidence: float = Field(ge=0.0, le=1.0)
    prep_needed: bool


class PrepBriefResult(BaseModel):
    title: str
    summary: str
    meeting_context: str
    talking_points: list[str] = Field(default_factory=list)
    questions_to_ask: list[str] = Field(default_factory=list)
    likely_questions: list[str] = Field(default_factory=list)
    suggested_answers: list[str] = Field(default_factory=list)
    risks_to_prepare: list[str] = Field(default_factory=list)
    checklist: list[str] = Field(default_factory=list)
    followup_plan: str = ""


class DraftResult(BaseModel):
    subject: str
    body: str
    tone: str
    reasoning_summary: str
    requires_approval: bool = True
