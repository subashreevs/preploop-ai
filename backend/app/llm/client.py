import time
from typing import TypeVar

from openai import OpenAI
from pydantic import BaseModel, ValidationError

from app.config import get_settings

T = TypeVar("T", bound=BaseModel)


class LLMClient:
    """Thin OpenAI wrapper around structured (JSON-schema) chat completions.

    Kept as a small seam (rather than calling the OpenAI SDK directly from
    agents) so tests can substitute a fake client that returns canned
    structured responses without ever hitting the network.
    """

    def __init__(self, api_key: str | None = None, model: str | None = None):
        settings = get_settings()
        self._api_key = api_key if api_key is not None else settings.openai_api_key
        self._model = model or settings.openai_chat_model
        self._client: OpenAI | None = None

    def _get_client(self) -> OpenAI:
        if not self._api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not configured. Set it in .env to run real agent calls."
            )
        if self._client is None:
            self._client = OpenAI(api_key=self._api_key)
        return self._client

    def complete_structured(
        self, *, system: str, user: str, response_model: type[T]
    ) -> tuple[T, int]:
        """Calls the chat model with a JSON-schema response format and validates
        the result against `response_model`. Retries once on validation failure.
        Returns (parsed_response, latency_ms).
        """
        client = self._get_client()
        schema = response_model.model_json_schema()
        start = time.monotonic()
        last_error: Exception | None = None

        for _attempt in range(2):
            response = client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": response_model.__name__,
                        "schema": schema,
                        "strict": False,
                    },
                },
            )
            raw = response.choices[0].message.content or ""
            try:
                parsed = response_model.model_validate_json(raw)
                latency_ms = int((time.monotonic() - start) * 1000)
                return parsed, latency_ms
            except ValidationError as exc:
                last_error = exc
                continue

        latency_ms = int((time.monotonic() - start) * 1000)
        raise last_error  # noqa: RSE102 - re-raising last validation failure
