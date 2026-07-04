# PrepLoop AI

**An agentic meeting, interview prep, thank-you, and follow-up assistant.**

PrepLoop AI connects Gmail, Google Calendar, and a personal knowledge base to
detect important conversations and meetings, retrieve grounded context,
generate source-grounded prep briefs, draft thank-you and follow-up emails,
and track everything through a human-approval queue with full observability.

This is **not** an email summarizer — it's an agentic workflow engine: detect
→ classify → retrieve context → generate a work product → suggest the next
action → require human approval before anything external happens → log every
tool call → learn from feedback.

## Status

Phase 1 (repo skeleton, data model, Docker Compose, demo seed data) and the
groundwork for Phase 2 (dashboard/inbox/meetings UI over seeded data) are in
place. Agents (LangGraph), RAG, real Google OAuth, and the evaluation/metrics
polish pass land in the phases that follow — see `Development Order` below.

## Architecture

```mermaid
flowchart TD
  A[Gmail API] --> B[Sync Service]
  C[Google Calendar API] --> B
  B --> D[PostgreSQL + pgvector]
  D --> E[Agent Orchestrator - LangGraph]
  F[Vector Store] --> E
  E --> G[Inbox Triage Agent]
  E --> H[Meeting Prep Agent]
  E --> I[Drafting Agent]
  E --> J[Follow-Up Agent]
  E --> K[Approval Agent]
  K --> L[Approval Queue UI]
  E --> M[Action Logs]
  E --> N[Prep Briefs]
```

## Tech Stack

- **Frontend**: Next.js, React, TypeScript, Tailwind CSS, TanStack Query, Zustand
- **Backend**: FastAPI, SQLAlchemy, Alembic, PostgreSQL, pgvector, Pydantic, Celery + Redis
- **AI**: OpenAI API (chat + embeddings), LangGraph for agent orchestration
- **DevOps**: Docker Compose, GitHub Actions, structured logging (structlog)

## Getting Started (Demo Mode)

Demo mode requires no Google credentials or OpenAI API key - it boots against
seeded data.

```bash
cp .env.example .env
docker compose up --build
```

- Backend: http://localhost:8000 (docs at `/docs`)
- Frontend: http://localhost:3000

The backend automatically seeds a demo user and demo data on first startup.
To re-seed manually: `make seed`.

## Safety & Human Approval

- **Low risk** (classify, summarize, generate a brief) runs automatically.
- **Medium risk** (create a draft, create a reminder) requires approval before execution.
- **High risk** (send email, modify calendar, archive/delete) requires explicit approval and is never auto-executed.
- Nothing is ever sent to a real inbox without an explicit `approve` → `execute` step, and demo mode never performs any real external action.

## Development Order

1. Repo skeleton, data model, Docker Compose, seed data *(done)*
2. Dashboard + demo UI over seeded data
3. Agents (LangGraph) + structured LLM outputs + approval queue
4. RAG (pgvector retrieval, source-grounded prep briefs)
5. Real Gmail/Calendar OAuth
6. Evaluation, metrics, polish, tests, CI

## Testing

```bash
make test-backend    # pytest
make test-frontend   # vitest
```

## Resume Bullets

- Built PrepLoop AI, an agentic meeting and interview assistant integrating Gmail API, Google Calendar API, FastAPI, Next.js, PostgreSQL, and vector search to detect upcoming interviews/meetings, retrieve related context, and generate source-grounded prep briefs.
- Implemented multi-agent workflows for inbox triage, meeting-context retrieval, interview preparation, thank-you email drafting, and follow-up tracking, with human-in-the-loop approval for all external actions.
- Designed observability and evaluation features including tool-call logs, confidence scores, draft acceptance tracking, user feedback, and follow-up state management to improve reliability and transparency of AI-driven workflows.
