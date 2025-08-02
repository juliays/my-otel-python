"""
OpenTelemetry Manager - A Python library for simplified OpenTelemetry integration.

This library provides a TelemetryManager class that simplifies the setup and usage
of OpenTelemetry for logging, distributed tracing, and metrics with configurable
exporters for console, Azure Application Insights, and Datadog.
"""

from .manager import TelemetryManager
from .exporters import (
    ExporterType, 
    ExporterConfig,
    create_console_config,
    create_app_insights_config,
    create_datadog_config,
    create_otlp_config
)
from .utils import get_trace_id, get_span_id, create_span_link
from .interfaces import TraceExporterFactory, MetricExporterFactory, LogExporterFactory
from .structured_logging import configure_structured_logging

__version__ = "0.1.0"
__all__ = [
    "TelemetryManager",
    "ExporterType", 
    "ExporterConfig",
    "create_console_config",
    "create_app_insights_config", 
    "create_datadog_config",
    "create_otlp_config",
    "get_trace_id",
    "get_span_id", 
    "create_span_link",
    "TraceExporterFactory",
    "MetricExporterFactory", 
    "LogExporterFactory",
    "configure_structured_logging"
]
