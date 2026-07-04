from app.agents.base import BaseAgent
from app.models.calendar_event import CalendarEvent
from app.models.email_thread import EmailThread
from app.models.knowledge_document import KnowledgeDocument


class ContextRetrievalAgent(BaseAgent):
    """Retrieves grounding context for a meeting.

    Phase 3 implementation is naive keyword/relation-based lookup (documents
    already linked via `related_doc_ids`/`related_thread_id`). Phase 4 swaps
    the document lookup for real pgvector similarity search behind the same
    `run()` signature.
    """

    name = "ContextRetrievalAgent"

    def run(self, event: CalendarEvent, workflow: str = "context_retrieval") -> dict:
        def _fetch():
            docs = []
            if event.related_doc_ids:
                docs = (
                    self.db.query(KnowledgeDocument)
                    .filter(KnowledgeDocument.id.in_(event.related_doc_ids))
                    .all()
                )
            thread = None
            if event.related_thread_id:
                thread = self.db.get(EmailThread, event.related_thread_id)
            return docs, thread

        docs, thread = self._call_tool(
            workflow=workflow,
            tool="db.fetch_related_context",
            input_summary=f"event={event.id}",
            fn=_fetch,
            source_ids=[str(event.id)],
        )

        sources_text_parts = [f"[{d.doc_type.value}] {d.title}: {d.content}" for d in docs]
        source_ids = [str(d.id) for d in docs]
        if thread:
            snippet = thread.snippet or (thread.raw_messages[0]["body"] if thread.raw_messages else "")
            sources_text_parts.append(f"[email_thread] {thread.subject}: {snippet}")
            source_ids.append(str(thread.id))

        return {
            "sources_text": "\n".join(sources_text_parts) or "(no sources found)",
            "source_ids": source_ids,
        }
