"""
Utility functions for OpenTelemetry operations.
"""

from typing import Optional, Dict, Any
from opentelemetry import trace
from opentelemetry.trace import Link, SpanContext, TraceFlags


def get_trace_id() -> Optional[str]:
    """
    Get the current trace ID.
    
    Returns:
        Current trace ID as hex string, or None if no active span
    """
    current_span = trace.get_current_span()
    if current_span and current_span.get_span_context().is_valid:
        return format(current_span.get_span_context().trace_id, '032x')
    return None


def get_span_id() -> Optional[str]:
    """
    Get the current span ID.
    
    Returns:
        Current span ID as hex string, or None if no active span
    """
    current_span = trace.get_current_span()
    if current_span and current_span.get_span_context().is_valid:
        return format(current_span.get_span_context().span_id, '016x')
    return None


def create_span_link(
    trace_id: str,
    span_id: str,
    attributes: Optional[Dict[str, Any]] = None
) -> Link:
    """
    Create a span link for distributed tracing.
    
    Args:
        trace_id: Trace ID to link to (hex string)
        span_id: Span ID to link to (hex string)
        attributes: Optional link attributes
        
    Returns:
        Link instance
    """
    trace_id_int = int(trace_id, 16)
    span_id_int = int(span_id, 16)
    
    span_context = SpanContext(
        trace_id=trace_id_int,
        span_id=span_id_int,
        is_remote=True,
        trace_flags=TraceFlags(0x01)  # Sampled
    )
    
    return Link(context=span_context, attributes=attributes)


def format_trace_id(trace_id: int) -> str:
    """Format trace ID as hex string."""
    return format(trace_id, '032x')


def format_span_id(span_id: int) -> str:
    """Format span ID as hex string."""
    return format(span_id, '016x')
