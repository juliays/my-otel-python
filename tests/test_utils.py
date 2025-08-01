"""
Tests for utility functions.
"""

import pytest
from telemetry_manager.utils import (
    get_trace_id, get_span_id, create_span_link,
    format_trace_id, format_span_id
)
from telemetry_manager import TelemetryManager, create_console_config


class TestUtils:
    
    def test_format_trace_id(self):
        """Test trace ID formatting."""
        trace_id = 0x12345678901234567890123456789012
        formatted = format_trace_id(trace_id)
        assert formatted == "12345678901234567890123456789012"
        assert len(formatted) == 32
    
    def test_format_span_id(self):
        """Test span ID formatting."""
        span_id = 0x1234567890123456
        formatted = format_span_id(span_id)
        assert formatted == "1234567890123456"
        assert len(formatted) == 16
    
    def test_get_trace_and_span_ids_with_active_span(self):
        """Test getting trace and span IDs with active span."""
        manager = TelemetryManager(service_name="test-service")
        manager.configure_exporters([create_console_config()])
        
        with manager.start_span("test-span"):
            trace_id = get_trace_id()
            span_id = get_span_id()
            
            assert trace_id is not None
            assert span_id is not None
            assert len(trace_id) == 32
            assert len(span_id) == 16
        
        manager.shutdown()
    
    def test_get_trace_and_span_ids_without_active_span(self):
        """Test getting trace and span IDs without active span."""
        trace_id = get_trace_id()
        span_id = get_span_id()
        
        assert trace_id is None
        assert span_id is None
    
    def test_create_span_link(self):
        """Test creating span links."""
        trace_id = "12345678901234567890123456789012"
        span_id = "1234567890123456"
        attributes = {"link.type": "follows_from"}
        
        link = create_span_link(trace_id, span_id, attributes)
        
        assert link is not None
        assert link.context.trace_id == int(trace_id, 16)
        assert link.context.span_id == int(span_id, 16)
        assert link.context.is_remote is True
        assert link.attributes == attributes
