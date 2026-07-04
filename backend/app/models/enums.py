import enum


class EmailCategory(str, enum.Enum):
    needs_reply = "needs_reply"
    fyi_only = "fyi_only"
    urgent = "urgent"
    waiting_on_someone = "waiting_on_someone"
    meeting_related = "meeting_related"
    job_recruiter = "job_recruiter"
    invoice_admin = "invoice_admin"
    low_priority = "low_priority"


class EmailPriority(str, enum.Enum):
    high = "high"
    medium = "medium"
    low = "low"


class EventType(str, enum.Enum):
    interview = "interview"
    recruiter_call = "recruiter_call"
    technical_interview = "technical_interview"
    professor_research_meeting = "professor_research_meeting"
    client_stakeholder_meeting = "client_stakeholder_meeting"
    team_sync = "team_sync"
    networking = "networking"
    general_meeting = "general_meeting"


class PrepStatus(str, enum.Enum):
    not_started = "not_started"
    in_progress = "in_progress"
    ready = "ready"


class DocType(str, enum.Enum):
    resume = "resume"
    project_note = "project_note"
    job_description = "job_description"
    company_note = "company_note"
    meeting_note = "meeting_note"
    user_preference = "user_preference"
    application_answer = "application_answer"


class BriefType(str, enum.Enum):
    interview = "interview"
    general_meeting = "general_meeting"


class ActionType(str, enum.Enum):
    thank_you_draft = "thank_you_draft"
    follow_up_draft = "follow_up_draft"
    create_reminder = "create_reminder"
    mark_followup_scheduled = "mark_followup_scheduled"
    send_email = "send_email"
    modify_calendar = "modify_calendar"
    archive_delete = "archive_delete"
    send_availability = "send_availability"
    invite_attendees = "invite_attendees"


class RiskLevel(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"


class ActionStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    edited = "edited"
    executed = "executed"
    failed = "failed"


class FollowupState(str, enum.Enum):
    user_needs_to_reply = "user_needs_to_reply"
    waiting_on_other_person = "waiting_on_other_person"
    no_response_after_followup = "no_response_after_followup"
    thank_you_sent = "thank_you_sent"
    followup_due = "followup_due"
    closed = "closed"


class LogStatus(str, enum.Enum):
    success = "success"
    failed = "failed"
    skipped = "skipped"


class FeedbackTargetType(str, enum.Enum):
    triage = "triage"
    prep_brief = "prep_brief"
    draft = "draft"
    meeting_type = "meeting_type"
