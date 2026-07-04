from app.agents.base import BaseAgent
from app.agents.memory_agent import MemoryAgent
from app.models.email_thread import EmailThread
from app.prompts.triage_prompt import SYSTEM_PROMPT, build_triage_prompt
from app.schemas.agent_io import TriageResult


def _is_from_user(from_field: str, user_email: str) -> bool:
    return user_email.lower() in from_field.lower()


def _label_messages(raw_messages: list[dict], user_email: str) -> str:
    """Annotates each message with who actually sent it, so the LLM can tell
    "I sent this and I'm waiting for a reply" apart from "they sent this and
    I need to reply" - the raw concatenated bodies alone don't carry that."""
    lines = []
    for m in raw_messages:
        sender = m.get("from", "")
        label = "SENT BY YOU" if _is_from_user(sender, user_email) else f"RECEIVED FROM: {sender}"
        lines.append(f"[{label}] ({m.get('date', 'unknown date')})\n{m.get('body', '')}")
    return "\n---\n".join(lines)


class InboxTriageAgent(BaseAgent):
    name = "InboxTriageAgent"

    def run(self, thread: EmailThread, workflow: str = "inbox_triage") -> TriageResult:
        preferences = MemoryAgent(self.db, self.user).render_preferences()
        body = _label_messages(thread.raw_messages, self.user.email)
        prompt = build_triage_prompt(thread.subject, thread.snippet, body, preferences)

        result = self._call_llm(
            workflow=workflow,
            system=SYSTEM_PROMPT,
            user_prompt=prompt,
            response_model=TriageResult,
            source_ids=[str(thread.id)],
        )

        thread.category = result.category
        thread.priority = result.priority
        thread.suggested_action = result.suggested_action
        thread.deadline = result.deadline
        thread.confidence = result.confidence
        thread.needs_human_review = result.needs_human_review
        self.db.commit()
        self.db.refresh(thread)
        return result
