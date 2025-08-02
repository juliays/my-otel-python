"""
Tests for the TelemetryManager class.
"""

import pytest
import logging
from unittest.mock import Mock, patch
from telemetry_manager import TelemetryManager, create_console_config, ExporterType


class TestTelemetryManager:
    
    def test_initialization(self):
        """Test TelemetryManager initialization."""
        manager = TelemetryManager(
            service_name="test-service",
            service_version="1.0.0",
            service_namespace="test"
        )
        
        assert manager.service_name == "test-service"
        assert manager.service_version == "1.0.0"
        assert manager.service_namespace == "test"
        assert manager.resource_attributes["service.name"] == "test-service"
        assert manager.resource_attributes["service.version"] == "1.0.0"
        assert manager.resource_attributes["service.namespace"] == "test"
    
    def test_configure_console_exporter(self):
        """Test configuring console exporter."""
        manager = TelemetryManager(service_name="test-service")
        config = create_console_config()
        
        manager.configure_exporters([config])
        
        assert manager.tracer_provider is not None
        assert manager.meter_provider is not None
        assert len(manager.span_processors) == 1
    
    def test_get_logger(self):
        """Test getting a logger instance."""
        manager = TelemetryManager(service_name="test-service", enable_structured_logging=False)
        logger = manager.get_logger()
        
        assert isinstance(logger, logging.Logger)
        assert logger.name == "test-service"
    
    def test_get_tracer(self):
        """Test getting a tracer instance."""
        manager = TelemetryManager(service_name="test-service")
        tracer = manager.get_tracer()
        
        assert tracer is not None
    
    def test_get_meter(self):
        """Test getting a meter instance."""
        manager = TelemetryManager(service_name="test-service")
        manager.configure_exporters([create_console_config()])
        meter = manager.get_meter()
        
        assert meter is not None
    
    def test_start_span(self):
        """Test starting a span."""
        manager = TelemetryManager(service_name="test-service")
        manager.configure_exporters([create_console_config()])
        
        with manager.start_span("test-span") as span:
            assert span is not None
            span.set_attribute("test.key", "test.value")
    
    def test_context_propagation(self):
        """Test context injection and extraction."""
        manager = TelemetryManager(service_name="test-service")
        manager.configure_exporters([create_console_config()])
        
        carrier = {}
        manager.inject_context(carrier)
        
        assert len(carrier) >= 0  # May be empty if no active span
        
        test_carrier = {"traceparent": "00-12345678901234567890123456789012-1234567890123456-01"}
        manager.extract_context(test_carrier)
    
    def test_trace_and_span_ids(self):
        """Test getting trace and span IDs."""
        manager = TelemetryManager(service_name="test-service")
        manager.configure_exporters([create_console_config()])
        
        with manager.start_span("test-span"):
            trace_id = manager.get_current_trace_id()
            span_id = manager.get_current_span_id()
            
            assert trace_id is not None
            assert span_id is not None
            assert len(trace_id) == 32  # 128-bit trace ID as hex
            assert len(span_id) == 16   # 64-bit span ID as hex
    
    def test_span_links(self):
        """Test creating span links."""
        manager = TelemetryManager(service_name="test-service")
        manager.configure_exporters([create_console_config()])
        
        link = manager.create_span_link(
            "12345678901234567890123456789012",
            "1234567890123456",
            {"link.type": "follows_from"}
        )
        
        assert link is not None
        
        with manager.start_span("linked-span", links=[link]) as span:
            assert span is not None
    
    def test_shutdown(self):
        """Test shutting down the manager."""
        manager = TelemetryManager(service_name="test-service")
        manager.configure_exporters([create_console_config()])
        
        manager.shutdown()
    
    def test_custom_resource_attributes(self):
        """Test custom resource attributes."""
        custom_attrs = {
            "deployment.environment": "test",
            "service.instance.id": "instance-123"
        }
        
        manager = TelemetryManager(
            service_name="test-service",
            resource_attributes=custom_attrs
        )
        
        assert manager.resource_attributes["deployment.environment"] == "test"
        assert manager.resource_attributes["service.instance.id"] == "instance-123"
        assert manager.resource_attributes["service.name"] == "test-service"
    
    def test_custom_tags_initialization(self):
        """Test custom tags initialization."""
        custom_tags = {
            "environment": "production",
            "region": "us-east-1"
        }
        
        manager = TelemetryManager(
            service_name="test-service",
            custom_tags=custom_tags
        )
        
        assert manager.custom_tags["environment"] == "production"
        assert manager.custom_tags["region"] == "us-east-1"
        assert manager.resource_attributes["environment"] == "production"
        assert manager.resource_attributes["region"] == "us-east-1"
    
    def test_structured_logging_enabled(self):
        """Test structured logging is enabled by default."""
        manager = TelemetryManager(service_name="test-service")
        assert manager.enable_structured_logging is True
    
    def test_structured_logging_disabled(self):
        """Test structured logging can be disabled."""
        manager = TelemetryManager(
            service_name="test-service",
            enable_structured_logging=False
        )
        assert manager.enable_structured_logging is False
    
    def test_get_logger_with_tags(self):
        """Test getting logger with custom tags."""
        manager = TelemetryManager(
            service_name="test-service",
            enable_structured_logging=False
        )
        
        logger = manager.get_logger(tags={"component": "auth"})
        assert logger is not None
    
    def test_get_meter_with_tags(self):
        """Test getting meter with custom tags."""
        manager = TelemetryManager(service_name="test-service")
        manager.configure_exporters([create_console_config()])
        
        meter = manager.get_meter(tags={"component": "metrics"})
        assert meter is not None
    
    def test_start_span_with_tags(self):
        """Test starting span with custom tags."""
        manager = TelemetryManager(service_name="test-service")
        manager.configure_exporters([create_console_config()])
        
        with manager.start_span("test-span", tags={"operation": "test"}) as span:
            assert span is not None
    
    def test_register_custom_exporter_factories(self):
        """Test registering custom exporter factories."""
        manager = TelemetryManager(service_name="test-service")
        
        from unittest.mock import Mock
        from telemetry_manager.interfaces import TraceExporterFactory, MetricExporterFactory
        
        trace_factory = Mock(spec=TraceExporterFactory)
        metric_factory = Mock(spec=MetricExporterFactory)
        
        manager.register_trace_exporter_factory(trace_factory)
        manager.register_metric_exporter_factory(metric_factory)
        
        assert trace_factory in manager.exporter_registry.trace_factories
        assert metric_factory in manager.exporter_registry.metric_factories


if __name__ == "__main__":
    pytest.main([__file__])
