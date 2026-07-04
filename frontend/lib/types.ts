export type EmailCategory =
  | "needs_reply"
  | "fyi_only"
  | "urgent"
  | "waiting_on_someone"
  | "meeting_related"
  | "job_recruiter"
  | "invoice_admin"
  | "low_priority";

export type EmailPriority = "high" | "medium" | "low";

export type EventType =
  | "interview"
  | "recruiter_call"
  | "technical_interview"
  | "professor_research_meeting"
  | "client_stakeholder_meeting"
  | "team_sync"
  | "networking"
  | "general_meeting";

export type PrepStatus = "not_started" | "in_progress" | "ready";

export type RiskLevel = "low" | "medium" | "high";

export type ActionStatus = "pending" | "approved" | "rejected" | "edited" | "executed" | "failed";

export type ActionType =
  | "thank_you_draft"
  | "follow_up_draft"
  | "create_reminder"
  | "mark_followup_scheduled"
  | "send_email"
  | "modify_calendar"
  | "archive_delete"
  | "send_availability"
  | "invite_attendees";

export interface EmailThread {
  id: string;
  subject: string;
  snippet: string | null;
  participants: string[];
  last_message_at: string | null;
  category: EmailCategory | null;
  priority: EmailPriority | null;
  suggested_action: string | null;
  deadline: string | null;
  confidence: number | null;
  needs_human_review: boolean;
}

export interface EmailThreadDetail extends EmailThread {
  raw_messages: { from: string; to: string[]; date: string; body: string }[];
}

export interface CalendarEvent {
  id: string;
  title: string;
  description: string | null;
  attendees: { email: string; name?: string }[];
  organizer_email: string | null;
  start_time: string;
  end_time: string;
  meeting_link: string | null;
  location: string | null;
  event_type: EventType | null;
  related_thread_id: string | null;
  prep_status: PrepStatus;
  followup_status: string | null;
}

export interface PrepBrief {
  id: string;
  event_id: string;
  brief_type: "interview" | "general_meeting";
  title: string;
  content: Record<string, unknown>;
  sources: unknown[];
  helpfulness_rating: number | null;
}

export interface ProposedAction {
  id: string;
  action_type: ActionType;
  risk_level: RiskLevel;
  status: ActionStatus;
  payload: Record<string, unknown>;
  reason: string | null;
  source_ids: string[];
  related_event_id: string | null;
  related_thread_id: string | null;
  created_at: string;
  decided_at: string | null;
  executed_at: string | null;
}

export interface AgentActionLog {
  id: string;
  workflow: string;
  agent: string;
  tool: string | null;
  input_summary: string | null;
  output_summary: string | null;
  source_ids: string[];
  risk_level: RiskLevel | null;
  status: "success" | "failed" | "skipped";
  latency_ms: number | null;
  error_message: string | null;
  created_at: string;
}

export interface UserPreference {
  id: string;
  key: string;
  value: Record<string, unknown>;
}

export interface DashboardPayload {
  today: CalendarEvent[];
  upcoming_meetings: CalendarEvent[];
  interview_prep: CalendarEvent[];
  needs_reply: EmailThread[];
  waiting_on_others: EmailThread[];
  thank_you_drafts: ProposedAction[];
  followups_due: {
    id: string;
    thread_id: string | null;
    event_id: string | null;
    state: string;
    due_date: string;
  }[];
  agent_activity: AgentActionLog[];
}

export interface Metrics {
  emails_triaged: number;
  meetings_prepared: number;
  drafts_generated: number;
  drafts_accepted: number;
  drafts_rejected: number;
  followups_created: number;
  classification_correction_rate: number | null;
  average_latency_ms: number | null;
  tool_call_success_rate: number | null;
}
