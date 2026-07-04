import time
from abc import ABC
from typing import TypeVar

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.llm.client import LLMClient
from app.models.agent_action_log import AgentActionLog
from app.models.enums import LogStatus, RiskLevel
from app.models.user import User

T = TypeVar("T", bound=BaseModel)


class BaseAgent(ABC):
    """Common contract every agent implements.

    Every LLM call and tool call automatically writes an AgentActionLog row -
    callers never need to remember to log; it happens inside `_call_llm` /
    `_call_tool` themselves.
    """

    name: str = "BaseAgent"

    def __init__(self, db: Session, user: User, llm: LLMClient | None = None):
        self.db = db
        self.user = user
        self.llm = llm or LLMClient()

    def _call_llm(
        self,
        *,
        workflow: str,
        system: str,
        user_prompt: str,
        response_model: type[T],
        source_ids: list[str] | None = None,
        tool: str = "llm.complete_structured",
    ) -> T:
        start = time.monotonic()
        try:
            result, latency_ms = self.llm.complete_structured(
                system=system, user=user_prompt, response_model=response_model
            )
            self._log(
                workflow=workflow,
                tool=tool,
                input_summary=user_prompt[:500],
                output_summary=result.model_dump_json()[:500],
                source_ids=source_ids or [],
                status=LogStatus.success,
                latency_ms=latency_ms,
            )
            return result
        except Exception as exc:
            latency_ms = int((time.monotonic() - start) * 1000)
            self._log(
                workflow=workflow,
                tool=tool,
                input_summary=user_prompt[:500],
                output_summary=None,
                source_ids=source_ids or [],
                status=LogStatus.failed,
                latency_ms=latency_ms,
                error_message=str(exc),
            )
            raise

    def _call_tool(
        self,
        *,
        workflow: str,
        tool: str,
        input_summary: str,
        fn,
        source_ids: list[str] | None = None,
    ):
        """Wraps a non-LLM tool call (DB lookup, future Gmail/Calendar call) with
        the same automatic logging `_call_llm` gets."""
        start = time.monotonic()
        try:
            result = fn()
            latency_ms = int((time.monotonic() - start) * 1000)
            self._log(
                workflow=workflow,
                tool=tool,
                input_summary=input_summary[:500],
                output_summary=str(result)[:500],
                source_ids=source_ids or [],
                status=LogStatus.success,
                latency_ms=latency_ms,
            )
            return result
        except Exception as exc:
            latency_ms = int((time.monotonic() - start) * 1000)
            self._log(
                workflow=workflow,
                tool=tool,
                input_summary=input_summary[:500],
                output_summary=None,
                source_ids=source_ids or [],
                status=LogStatus.failed,
                latency_ms=latency_ms,
                error_message=str(exc),
            )
            raise

    def _log(
        self,
        *,
        workflow: str,
        tool: str | None,
        input_summary: str | None,
        output_summary: str | None,
        source_ids: list[str],
        status: LogStatus,
        latency_ms: int | None,
        error_message: str | None = None,
        risk_level: RiskLevel | None = None,
    ) -> None:
        log = AgentActionLog(
            user_id=self.user.id,
            workflow=workflow,
            agent=self.name,
            tool=tool,
            input_summary=input_summary,
            output_summary=output_summary,
            source_ids=source_ids,
            risk_level=risk_level,
            status=status,
            latency_ms=latency_ms,
            error_message=error_message,
        )
        self.db.add(log)
        self.db.commit()
