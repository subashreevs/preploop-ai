import logging
import re

import structlog

_SECRET_PATTERNS = [
    re.compile(r"(token|secret|password|key)[\"']?\s*[:=]\s*[\"']?([^\s\"',}]+)", re.IGNORECASE),
]


def _mask_secrets(_, __, event_dict):
    for key in ("google_oauth_token_encrypted", "google_refresh_token_encrypted", "token"):
        if key in event_dict:
            event_dict[key] = "***REDACTED***"
    message = event_dict.get("event")
    if isinstance(message, str):
        for pattern in _SECRET_PATTERNS:
            message = pattern.sub(lambda m: f"{m.group(1)}=***REDACTED***", message)
        event_dict["event"] = message
    return event_dict


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            _mask_secrets,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str):
    return structlog.get_logger(name)
