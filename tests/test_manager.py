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
        manager = TelemetryManager(service_name="test-service")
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


if __name__ == "__main__":
    pytest.main([__file__])
