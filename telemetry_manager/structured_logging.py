"""
Structured logging configuration with OpenTelemetry integration.
"""

import structlog
from opentelemetry import trace
from typing import Dict, Any, Optional


def add_open_telemetry_spans(logger, method_name, event_dict):
    """
    Add OpenTelemetry span and trace information to log records.
    Based on structlog documentation example.
    """
    span = trace.get_current_span()
    if span != trace.INVALID_SPAN:
        ctx = span.get_span_context()
        event_dict["trace_id"] = format(ctx.trace_id, "032x")
        event_dict["span_id"] = format(ctx.span_id, "016x")
    return event_dict


def configure_structured_logging(custom_tags: Optional[Dict[str, Any]] = None):
    """Configure structlog with OpenTelemetry integration."""
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        add_open_telemetry_spans,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ]
    
    if custom_tags:
        def add_custom_tags(logger, method_name, event_dict):
            event_dict.update(custom_tags)
            return event_dict
        processors.insert(-1, add_custom_tags)
    
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
