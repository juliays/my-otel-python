"""
Main TelemetryManager class for OpenTelemetry integration.
"""

import logging
import os
from typing import Dict, Any, Optional, List, Union, ContextManager
from contextlib import contextmanager

from opentelemetry import trace, metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import ConsoleMetricExporter, PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from opentelemetry.trace import Span, Link
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

from .exporters import ExporterConfig, ExporterType
from .utils import get_trace_id, get_span_id, create_span_link


class TelemetryManager:
    """
    A comprehensive telemetry manager for OpenTelemetry integration.
    
    Provides simplified access to logging, distributed tracing, and metrics
    with configurable exporters for console, Azure Application Insights, and Datadog.
    """
    
    def __init__(
        self,
        service_name: str,
        service_version: str = "1.0.0",
        service_namespace: Optional[str] = None,
        resource_attributes: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize the TelemetryManager.
        
        Args:
            service_name: Name of the service
            service_version: Version of the service
            service_namespace: Namespace of the service
            resource_attributes: Additional resource attributes
        """
        self.service_name = service_name
        self.service_version = service_version
        self.service_namespace = service_namespace
        
        self.resource_attributes = {
            "service.name": service_name,
            "service.version": service_version,
        }
        
        if service_namespace:
            self.resource_attributes["service.namespace"] = service_namespace
            
        if resource_attributes:
            self.resource_attributes.update(resource_attributes)
        
        self.resource = Resource.create(self.resource_attributes)
        
        self.tracer_provider: Optional[TracerProvider] = None
        self.meter_provider: Optional[MeterProvider] = None
        
        self.logging_instrumentor: Optional[LoggingInstrumentor] = None
        
        self.span_processors: List[BatchSpanProcessor] = []
        self.metric_readers: List[PeriodicExportingMetricReader] = []
        
        self.logger = logging.getLogger(service_name)
        
        self.propagator = TraceContextTextMapPropagator()
    
    def configure_exporters(self, configs: List[ExporterConfig]) -> None:
        """
        Configure telemetry exporters.
        
        Args:
            configs: List of exporter configurations
        """
        if not self.tracer_provider:
            self.tracer_provider = TracerProvider(resource=self.resource)
            trace.set_tracer_provider(self.tracer_provider)
        
        if not self.meter_provider:
            metric_readers = []
            
        for config in configs:
            trace_exporter = self._create_trace_exporter(config)
            if trace_exporter:
                processor = BatchSpanProcessor(trace_exporter)
                self.tracer_provider.add_span_processor(processor)
                self.span_processors.append(processor)
            
            metric_exporter = self._create_metric_exporter(config)
            if metric_exporter:
                reader = PeriodicExportingMetricReader(
                    exporter=metric_exporter,
                    export_interval_millis=10000  # 10 seconds
                )
                metric_readers.append(reader)
                self.metric_readers.append(reader)
        
        if not self.meter_provider and metric_readers:
            self.meter_provider = MeterProvider(
                resource=self.resource,
                metric_readers=metric_readers
            )
            metrics.set_meter_provider(self.meter_provider)
        elif self.meter_provider is None:
            self.meter_provider = MeterProvider(resource=self.resource)
            metrics.set_meter_provider(self.meter_provider)
    
    def _create_trace_exporter(self, config: ExporterConfig):
        """Create a trace exporter based on configuration."""
        if config.exporter_type == ExporterType.CONSOLE:
            return ConsoleSpanExporter()
        
        elif config.exporter_type == ExporterType.APP_INSIGHTS:
            try:
                from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter
                
                if config.connection_string:
                    return AzureMonitorTraceExporter(
                        connection_string=config.connection_string
                    )
                elif config.instrumentation_key:
                    return AzureMonitorTraceExporter(
                        instrumentation_key=config.instrumentation_key
                    )
            except ImportError:
                self.logger.warning(
                    "Azure Monitor exporter not available. Install azure-monitor-opentelemetry-exporter"
                )
                return None
        
        elif config.exporter_type == ExporterType.DATADOG:
            try:
                from opentelemetry.exporter.datadog import DatadogExporter
                
                return DatadogExporter(
                    agent_url=f"https://trace-agent.{config.site or 'datadoghq.com'}",
                    service=config.service or self.service_name,
                    env=config.env,
                    version=config.version,
                    tags={
                        "dd.api_key": config.api_key
                    }
                )
            except ImportError:
                self.logger.warning(
                    "Datadog exporter not available. Install with: pip install opentelemetry-manager[datadog]"
                )
                return None
        
        elif config.exporter_type == ExporterType.OTLP_HTTP:
            try:
                from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
                
                return OTLPSpanExporter(
                    endpoint=config.endpoint,
                    headers=config.headers,
                    timeout=config.timeout
                )
            except ImportError:
                self.logger.warning(
                    "OTLP HTTP exporter not available. Install opentelemetry-exporter-otlp-proto-http"
                )
                return None
        
        elif config.exporter_type == ExporterType.OTLP_GRPC:
            try:
                from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
                
                return OTLPSpanExporter(
                    endpoint=config.endpoint,
                    headers=config.headers,
                    timeout=config.timeout
                )
            except ImportError:
                self.logger.warning(
                    "OTLP gRPC exporter not available. Install opentelemetry-exporter-otlp-proto-grpc"
                )
                return None
        
        elif config.exporter_type == ExporterType.JAEGER:
            try:
                from opentelemetry.exporter.jaeger.thrift import JaegerExporter
                
                return JaegerExporter(
                    agent_host_name=config.endpoint or "localhost",
                    agent_port=14268
                )
            except ImportError:
                self.logger.warning(
                    "Jaeger exporter not available. Install opentelemetry-exporter-jaeger"
                )
                return None
        
        return None
    
    def _create_metric_exporter(self, config: ExporterConfig):
        """Create a metric exporter based on configuration."""
        if config.exporter_type == ExporterType.CONSOLE:
            return ConsoleMetricExporter()
        
        elif config.exporter_type == ExporterType.APP_INSIGHTS:
            try:
                from azure.monitor.opentelemetry.exporter import AzureMonitorMetricExporter
                
                if config.connection_string:
                    return AzureMonitorMetricExporter(
                        connection_string=config.connection_string
                    )
                elif config.instrumentation_key:
                    return AzureMonitorMetricExporter(
                        instrumentation_key=config.instrumentation_key
                    )
            except ImportError:
                self.logger.warning(
                    "Azure Monitor metric exporter not available"
                )
                return None
        
        elif config.exporter_type == ExporterType.OTLP_HTTP:
            try:
                from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
                
                return OTLPMetricExporter(
                    endpoint=config.endpoint,
                    headers=config.headers,
                    timeout=config.timeout
                )
            except ImportError:
                self.logger.warning(
                    "OTLP HTTP metric exporter not available"
                )
                return None
        
        elif config.exporter_type == ExporterType.OTLP_GRPC:
            try:
                from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
                
                return OTLPMetricExporter(
                    endpoint=config.endpoint,
                    headers=config.headers,
                    timeout=config.timeout
                )
            except ImportError:
                self.logger.warning(
                    "OTLP gRPC metric exporter not available"
                )
                return None
        
        return None
    
    def get_logger(self, name: Optional[str] = None) -> logging.Logger:
        """
        Get a logger instance with OpenTelemetry integration.
        
        Args:
            name: Logger name (defaults to service name)
            
        Returns:
            Configured logger instance
        """
        logger_name = name or self.service_name
        logger = logging.getLogger(logger_name)
        
        if not self.logging_instrumentor:
            self.logging_instrumentor = LoggingInstrumentor()
            self.logging_instrumentor.instrument(set_logging_format=True)
        
        return logger
    
    def get_tracer(self, name: Optional[str] = None, version: Optional[str] = None):
        """
        Get a tracer instance.
        
        Args:
            name: Tracer name (defaults to service name)
            version: Tracer version (defaults to service version)
            
        Returns:
            Tracer instance
        """
        tracer_name = name or self.service_name
        tracer_version = version or self.service_version
        
        return trace.get_tracer(tracer_name, tracer_version)
    
    def get_meter(self, name: Optional[str] = None, version: Optional[str] = None):
        """
        Get a meter instance.
        
        Args:
            name: Meter name (defaults to service name)
            version: Meter version (defaults to service version)
            
        Returns:
            Meter instance
        """
        meter_name = name or self.service_name
        meter_version = version or self.service_version
        
        return metrics.get_meter(meter_name, meter_version)
    
    @contextmanager
    def start_span(
        self,
        name: str,
        attributes: Optional[Dict[str, Any]] = None,
        links: Optional[List[Link]] = None,
        tracer_name: Optional[str] = None
    ) -> ContextManager[Span]:
        """
        Start a new span as a context manager.
        
        Args:
            name: Span name
            attributes: Span attributes
            links: Span links for distributed tracing
            tracer_name: Custom tracer name
            
        Yields:
            Span instance
        """
        tracer = self.get_tracer(tracer_name)
        
        with tracer.start_as_current_span(
            name=name,
            attributes=attributes,
            links=links
        ) as span:
            yield span
    
    def create_span_link(
        self,
        trace_id: str,
        span_id: str,
        attributes: Optional[Dict[str, Any]] = None
    ) -> Link:
        """
        Create a span link for distributed tracing.
        
        Args:
            trace_id: Trace ID to link to
            span_id: Span ID to link to
            attributes: Link attributes
            
        Returns:
            Link instance
        """
        return create_span_link(trace_id, span_id, attributes)
    
    def get_current_trace_id(self) -> Optional[str]:
        """Get the current trace ID."""
        return get_trace_id()
    
    def get_current_span_id(self) -> Optional[str]:
        """Get the current span ID."""
        return get_span_id()
    
    def inject_context(self, carrier: Dict[str, str]) -> None:
        """
        Inject the current trace context into a carrier (e.g., HTTP headers).
        
        Args:
            carrier: Dictionary to inject context into
        """
        self.propagator.inject(carrier)
    
    def extract_context(self, carrier: Dict[str, str]) -> None:
        """
        Extract trace context from a carrier and set it as current.
        
        Args:
            carrier: Dictionary containing trace context
        """
        context = self.propagator.extract(carrier)
        trace.set_span_in_context(trace.get_current_span(), context)
    
    def shutdown(self) -> None:
        """Shutdown all telemetry providers and exporters."""
        for processor in self.span_processors:
            processor.shutdown()
        
        if self.tracer_provider:
            self.tracer_provider.shutdown()
        
        if self.meter_provider:
            self.meter_provider.shutdown()
        
        if self.logging_instrumentor:
            self.logging_instrumentor.uninstrument()
