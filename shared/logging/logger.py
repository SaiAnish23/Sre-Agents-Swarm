"""
Structured JSON logging for all agents and services.
"""

from __future__ import annotations

import logging
import sys
from contextvars import ContextVar
from typing import Any

import structlog
from structlog.contextvars import bind_contextvars, clear_contextvars, merge_contextvars

_correlation_id: ContextVar[str] = ContextVar("correlation_id", default="")
_trace_id: ContextVar[str] = ContextVar("trace_id", default="")


def configure_logging(
    service_name: str,
    log_level: str = "INFO",
    log_format: str = "json",
) -> None:
    """Configure structlog for a service or agent."""
    bind_contextvars(service=service_name)

    shared_processors: list[Any] = [
        merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.ExceptionRenderer(),
    ]

    if log_format == "json":
        renderer = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=shared_processors + [renderer],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelName(log_level.upper())
        ),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.getLevelName(log_level.upper()),
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Return a named structlog logger."""
    return structlog.get_logger(name)


def bind_context(
    correlation_id: str | None = None,
    trace_id: str | None = None,
    **extra: Any,
) -> None:
    """Bind fields to the current async context."""
    context: dict[str, Any] = {**extra}
    if correlation_id:
        context["correlation_id"] = correlation_id
    if trace_id:
        context["trace_id"] = trace_id
    bind_contextvars(**context)


def clear_context() -> None:
    """Clear all context variables for the current async Task."""
    clear_contextvars()
