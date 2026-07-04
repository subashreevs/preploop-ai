"""initial schema

Revision ID: 0002_initial_schema
Revises: 0001_enable_pgvector
Create Date: 2026-07-04

"""
import pgvector.sqlalchemy
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002_initial_schema"
down_revision = "0001_enable_pgvector"
branch_labels = None
depends_on = None

EMBEDDING_DIM = 1536


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("google_oauth_token_encrypted", sa.String(), nullable=True),
        sa.Column("google_refresh_token_encrypted", sa.String(), nullable=True),
        sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "email_threads",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("gmail_thread_id", sa.String(255), nullable=True),
        sa.Column("seed_key", sa.String(255), nullable=True),
        sa.Column("subject", sa.String(500), nullable=False),
        sa.Column("snippet", sa.Text(), nullable=True),
        sa.Column("participants", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("last_message_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("raw_messages", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column(
            "category",
            sa.Enum(
                "needs_reply", "fyi_only", "urgent", "waiting_on_someone", "meeting_related",
                "job_recruiter", "invoice_admin", "low_priority", name="email_category",
            ),
            nullable=True,
        ),
        sa.Column(
            "priority", sa.Enum("high", "medium", "low", name="email_priority"), nullable=True
        ),
        sa.Column("suggested_action", sa.Text(), nullable=True),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("needs_human_review", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_index("ix_email_threads_user_id", "email_threads", ["user_id"])
    op.create_index("ix_email_threads_seed_key", "email_threads", ["seed_key"])

    op.create_table(
        "calendar_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("google_event_id", sa.String(255), nullable=True),
        sa.Column("seed_key", sa.String(255), nullable=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("description", sa.String(), nullable=True),
        sa.Column("attendees", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("organizer_email", sa.String(320), nullable=True),
        sa.Column("start_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("meeting_link", sa.String(1000), nullable=True),
        sa.Column("location", sa.String(500), nullable=True),
        sa.Column(
            "event_type",
            sa.Enum(
                "interview", "recruiter_call", "technical_interview",
                "professor_research_meeting", "client_stakeholder_meeting", "team_sync",
                "networking", "general_meeting", name="event_type",
            ),
            nullable=True,
        ),
        sa.Column(
            "related_thread_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("email_threads.id"),
            nullable=True,
        ),
        sa.Column("related_doc_ids", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column(
            "prep_status",
            sa.Enum("not_started", "in_progress", "ready", name="prep_status"),
            nullable=False,
            server_default="not_started",
        ),
    )
    op.create_index("ix_calendar_events_user_id", "calendar_events", ["user_id"])
    op.create_index("ix_calendar_events_seed_key", "calendar_events", ["seed_key"])

    op.create_table(
        "knowledge_documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("seed_key", sa.String(255), nullable=True),
        sa.Column(
            "doc_type",
            sa.Enum(
                "resume", "project_note", "job_description", "company_note", "meeting_note",
                "user_preference", "application_answer", name="doc_type",
            ),
            nullable=False,
        ),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("doc_metadata", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("embedding", pgvector.sqlalchemy.Vector(EMBEDDING_DIM), nullable=True),
    )
    op.create_index("ix_knowledge_documents_user_id", "knowledge_documents", ["user_id"])
    op.create_index("ix_knowledge_documents_seed_key", "knowledge_documents", ["seed_key"])

    op.create_table(
        "prep_briefs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "event_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("calendar_events.id"), nullable=False
        ),
        sa.Column(
            "brief_type", sa.Enum("interview", "general_meeting", name="brief_type"), nullable=False
        ),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("content", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("sources", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("helpfulness_rating", sa.Integer(), nullable=True),
    )
    op.create_index("ix_prep_briefs_user_id", "prep_briefs", ["user_id"])
    op.create_index("ix_prep_briefs_event_id", "prep_briefs", ["event_id"])

    op.create_table(
        "proposed_actions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "action_type",
            sa.Enum(
                "thank_you_draft", "follow_up_draft", "create_reminder",
                "mark_followup_scheduled", "send_email", "modify_calendar", "archive_delete",
                "send_availability", "invite_attendees", name="action_type",
            ),
            nullable=False,
        ),
        sa.Column("risk_level", sa.Enum("low", "medium", "high", name="risk_level"), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "pending", "approved", "rejected", "edited", "executed", "failed",
                name="action_status",
            ),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("payload", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("source_ids", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column(
            "related_event_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("calendar_events.id"),
            nullable=True,
        ),
        sa.Column(
            "related_thread_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("email_threads.id"),
            nullable=True,
        ),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("executed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_proposed_actions_user_id", "proposed_actions", ["user_id"])

    op.create_table(
        "followups",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "thread_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("email_threads.id"), nullable=True
        ),
        sa.Column(
            "event_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("calendar_events.id"), nullable=True
        ),
        sa.Column("meeting_type", sa.String(100), nullable=True),
        sa.Column(
            "state",
            sa.Enum(
                "user_needs_to_reply", "waiting_on_other_person", "no_response_after_followup",
                "thank_you_sent", "followup_due", "closed", name="followup_state",
            ),
            nullable=False,
        ),
        sa.Column("due_date", sa.Date(), nullable=False),
        sa.Column("last_checked_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_followups_user_id", "followups", ["user_id"])

    op.create_table(
        "user_preferences",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("key", sa.String(255), nullable=False),
        sa.Column("value", sa.JSON(), nullable=False, server_default="{}"),
        sa.UniqueConstraint("user_id", "key", name="uq_user_preference_key"),
    )
    op.create_index("ix_user_preferences_user_id", "user_preferences", ["user_id"])

    op.create_table(
        "agent_action_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("workflow", sa.String(255), nullable=False),
        sa.Column("agent", sa.String(255), nullable=False),
        sa.Column("tool", sa.String(255), nullable=True),
        sa.Column("input_summary", sa.Text(), nullable=True),
        sa.Column("output_summary", sa.Text(), nullable=True),
        sa.Column("source_ids", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("risk_level", sa.Enum("low", "medium", "high", name="log_risk_level"), nullable=True),
        sa.Column(
            "status", sa.Enum("success", "failed", "skipped", name="log_status"), nullable=False
        ),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
    )
    op.create_index("ix_agent_action_logs_user_id", "agent_action_logs", ["user_id"])

    op.create_table(
        "feedback",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "target_type",
            sa.Enum(
                "triage", "prep_brief", "draft", "meeting_type", name="feedback_target_type"
            ),
            nullable=False,
        ),
        sa.Column("target_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("rating", sa.Integer(), nullable=True),
        sa.Column("correct", sa.Boolean(), nullable=True),
        sa.Column("corrected_value", sa.JSON(), nullable=True),
        sa.Column("comment", sa.Text(), nullable=True),
    )
    op.create_index("ix_feedback_user_id", "feedback", ["user_id"])


def downgrade() -> None:
    op.drop_table("feedback")
    op.drop_table("agent_action_logs")
    op.drop_table("user_preferences")
    op.drop_table("followups")
    op.drop_table("proposed_actions")
    op.drop_table("prep_briefs")
    op.drop_table("knowledge_documents")
    op.drop_table("calendar_events")
    op.drop_table("email_threads")
    op.drop_table("users")

    for enum_name in (
        "email_category", "email_priority", "event_type", "prep_status", "doc_type",
        "brief_type", "action_type", "risk_level", "action_status", "followup_state",
        "log_risk_level", "log_status", "feedback_target_type",
    ):
        op.execute(f"DROP TYPE IF EXISTS {enum_name}")
