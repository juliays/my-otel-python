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
import structlog

from .exporters import ExporterConfig, ExporterType
from .utils import get_trace_id, get_span_id, create_span_link
from .exporter_factories import ExporterFactoryRegistry
from .structured_logging import configure_structured_logging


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
        resource_attributes: Optional[Dict[str, Any]] = None,
        custom_tags: Optional[Dict[str, Any]] = None,
        enable_structured_logging: bool = True
    ):
        """
        Initialize the TelemetryManager.
        
        Args:
            service_name: Name of the service
            service_version: Version of the service
            service_namespace: Namespace of the service
            resource_attributes: Additional resource attributes
            custom_tags: Custom tags to add to all telemetry
            enable_structured_logging: Whether to enable structured logging with structlog
        """
        self.service_name = service_name
        self.service_version = service_version
        self.service_namespace = service_namespace
        self.custom_tags = custom_tags or {}
        self.enable_structured_logging = enable_structured_logging
        
        self.resource_attributes = {
            "service.name": service_name,
            "service.version": service_version,
        }
        
        if service_namespace:
            self.resource_attributes["service.namespace"] = service_namespace
            
        if resource_attributes:
            self.resource_attributes.update(resource_attributes)
        
        if self.custom_tags:
            self.resource_attributes.update(self.custom_tags)
        
        self.resource = Resource.create(self.resource_attributes)
        
        self.tracer_provider: Optional[TracerProvider] = None
        self.meter_provider: Optional[MeterProvider] = None
        
        self.logging_instrumentor: Optional[LoggingInstrumentor] = None
        
        self.span_processors: List[BatchSpanProcessor] = []
        self.metric_readers: List[PeriodicExportingMetricReader] = []
        
        self.logger = logging.getLogger(service_name)
        
        self.propagator = TraceContextTextMapPropagator()
        
        self.exporter_registry = ExporterFactoryRegistry()
        
        if self.enable_structured_logging:
            configure_structured_logging(self.custom_tags)
    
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
            trace_exporter = self.exporter_registry.create_trace_exporter(config)
            if trace_exporter:
                processor = BatchSpanProcessor(trace_exporter)
                self.tracer_provider.add_span_processor(processor)
                self.span_processors.append(processor)
            
            metric_exporter = self.exporter_registry.create_metric_exporter(config)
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
    
    def register_trace_exporter_factory(self, factory):
        """Register a custom trace exporter factory."""
        self.exporter_registry.register_trace_factory(factory)
    
    def register_metric_exporter_factory(self, factory):
        """Register a custom metric exporter factory."""
        self.exporter_registry.register_metric_factory(factory)
    
    def get_logger(self, name: Optional[str] = None, tags: Optional[Dict[str, Any]] = None):
        """
        Get a logger instance with OpenTelemetry integration.
        
        Args:
            name: Logger name (defaults to service name)
            tags: Additional tags to include in logs
            
        Returns:
            Configured logger instance
        """
        logger_name = name or self.service_name
        
        if not self.logging_instrumentor:
            self.logging_instrumentor = LoggingInstrumentor()
            self.logging_instrumentor.instrument(set_logging_format=True)
        
        if self.enable_structured_logging:
            logger = structlog.get_logger(logger_name)
            if tags:
                logger = logger.bind(**tags)
            if self.custom_tags:
                logger = logger.bind(**self.custom_tags)
            return logger
        else:
            return logging.getLogger(logger_name)
    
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
    
    def get_meter(self, name: Optional[str] = None, version: Optional[str] = None, tags: Optional[Dict[str, Any]] = None):
        """
        Get a meter instance.
        
        Args:
            name: Meter name (defaults to service name)
            version: Meter version (defaults to service version)
            tags: Additional tags to include in metrics
            
        Returns:
            Meter instance with custom tags support
        """
        meter_name = name or self.service_name
        meter_version = version or self.service_version
        
        meter = metrics.get_meter(meter_name, meter_version)
        
        if tags or self.custom_tags:
            combined_tags = {}
            if self.custom_tags:
                combined_tags.update(self.custom_tags)
            if tags:
                combined_tags.update(tags)
            
            class TaggedMeter:
                def __init__(self, meter, default_tags):
                    self._meter = meter
                    self._default_tags = default_tags
                
                def create_counter(self, name, description=None, unit=None):
                    counter = self._meter.create_counter(
                        name=name, 
                        description=description or "", 
                        unit=unit or ""
                    )
                    
                    class TaggedCounter:
                        def __init__(self, counter, default_tags):
                            self._counter = counter
                            self._default_tags = default_tags
                        
                        def add(self, amount, attributes=None):
                            combined_attrs = dict(self._default_tags)
                            if attributes:
                                combined_attrs.update(attributes)
                            self._counter.add(amount, combined_attrs)
                    
                    return TaggedCounter(counter, self._default_tags)
                
                def create_histogram(self, name, description=None, unit=None):
                    histogram = self._meter.create_histogram(
                        name=name, 
                        description=description or "", 
                        unit=unit or ""
                    )
                    
                    class TaggedHistogram:
                        def __init__(self, histogram, default_tags):
                            self._histogram = histogram
                            self._default_tags = default_tags
                        
                        def record(self, amount, attributes=None):
                            combined_attrs = dict(self._default_tags)
                            if attributes:
                                combined_attrs.update(attributes)
                            self._histogram.record(amount, combined_attrs)
                    
                    return TaggedHistogram(histogram, self._default_tags)
                
                def create_gauge(self, name, description=None, unit=None):
                    gauge = self._meter.create_gauge(
                        name=name, 
                        description=description or "", 
                        unit=unit or ""
                    )
                    
                    class TaggedGauge:
                        def __init__(self, gauge, default_tags):
                            self._gauge = gauge
                            self._default_tags = default_tags
                        
                        def set(self, amount, attributes=None):
                            combined_attrs = dict(self._default_tags)
                            if attributes:
                                combined_attrs.update(attributes)
                            self._gauge.set(amount, combined_attrs)
                    
                    return TaggedGauge(gauge, self._default_tags)
            
            return TaggedMeter(meter, combined_tags)
        
        return meter
    
    @contextmanager
    def start_span(
        self,
        name: str,
        attributes: Optional[Dict[str, Any]] = None,
        links: Optional[List[Link]] = None,
        tracer_name: Optional[str] = None,
        tags: Optional[Dict[str, Any]] = None
    ) -> ContextManager[Span]:
        """
        Start a new span as a context manager.
        
        Args:
            name: Span name
            attributes: Span attributes
            links: Span links for distributed tracing
            tracer_name: Custom tracer name
            tags: Additional tags to include in span
            
        Yields:
            Span instance
        """
        tracer = self.get_tracer(tracer_name)
        
        combined_attributes = {}
        if self.custom_tags:
            combined_attributes.update(self.custom_tags)
        if attributes:
            combined_attributes.update(attributes)
        if tags:
            combined_attributes.update(tags)
        
        with tracer.start_as_current_span(
            name=name,
            attributes=combined_attributes if combined_attributes else None,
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
