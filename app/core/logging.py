from __future__ import annotations

import logging
import sys
import uuid
from contextvars import ContextVar
from typing import Any, Dict

import structlog

correlation_id: ContextVar[str | None] = ContextVar("correlation_id", default=None)


def get_correlation_id() -> str:
    current = correlation_id.get()
    if current is None:
        current = uuid.uuid4().hex
        correlation_id.set(current)
    return current


def set_correlation_id(value: str | None) -> None:
    correlation_id.set(value)


def configure_logging() -> None:
    timestamper = structlog.processors.TimeStamper(fmt="iso")
    shared_processors = [
        structlog.contextvars.merge_contextvars,
        timestamper,
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    structlog.configure(
        processors=shared_processors
        + [
            structlog.processors.EventRenamer("message"),
            structlog.dev.ConsoleRenderer(colors=False),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(structlog.stdlib.ProcessorFormatter(
        processors=shared_processors
        + [structlog.stdlib.ProcessorFormatter.wrap_for_formatter(structlog.processors.JSONRenderer())],
        foreign_pre_chain=shared_processors,
    ))

    root_logger = logging.getLogger()
    root_logger.handlers = [handler]
    root_logger.setLevel(logging.INFO)


def bind_request_context(**kwargs: Any) -> Dict[str, Any]:
    context = {"correlation_id": get_correlation_id()}
    context.update(kwargs)
    structlog.contextvars.bind_contextvars(**context)
    return context
