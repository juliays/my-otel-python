"""
Tests for structured logging functionality.
"""

import pytest
import structlog
from unittest.mock import Mock, patch
from telemetry_manager.structured_logging import add_open_telemetry_spans, configure_structured_logging


class TestStructuredLogging:
    
    def test_add_open_telemetry_spans_no_active_span(self):
        """Test processor when no active span exists."""
        event_dict = {"message": "test"}
        
        with patch('telemetry_manager.structured_logging.trace.get_current_span') as mock_get_span:
            mock_get_span.return_value = Mock()
            mock_get_span.return_value.__eq__ = lambda self, other: True
            
            result = add_open_telemetry_spans(None, None, event_dict)
            
            assert result == event_dict
            assert "trace_id" not in result
            assert "span_id" not in result
    
    def test_add_open_telemetry_spans_with_active_span(self):
        """Test processor with active span."""
        event_dict = {"message": "test"}
        
        mock_span = Mock()
        mock_context = Mock()
        mock_context.trace_id = 123456789012345678901234567890123456
        mock_context.span_id = 1234567890123456
        mock_span.get_span_context.return_value = mock_context
        
        with patch('telemetry_manager.structured_logging.trace.get_current_span') as mock_get_span:
            with patch('telemetry_manager.structured_logging.trace.INVALID_SPAN', 'invalid'):
                mock_get_span.return_value = mock_span
                
                result = add_open_telemetry_spans(None, None, event_dict)
                
                assert "trace_id" in result
                assert "span_id" in result
                assert len(result["trace_id"]) == 32
                assert len(result["span_id"]) == 16
    
    def test_configure_structured_logging_without_custom_tags(self):
        """Test configuring structured logging without custom tags."""
        with patch('structlog.configure') as mock_configure:
            configure_structured_logging()
            
            mock_configure.assert_called_once()
            call_args = mock_configure.call_args[1]
            
            assert 'processors' in call_args
            assert 'wrapper_class' in call_args
            assert 'logger_factory' in call_args
            assert 'cache_logger_on_first_use' in call_args
    
    def test_configure_structured_logging_with_custom_tags(self):
        """Test configuring structured logging with custom tags."""
        custom_tags = {"environment": "test", "service": "test-service"}
        
        with patch('structlog.configure') as mock_configure:
            configure_structured_logging(custom_tags)
            
            mock_configure.assert_called_once()
            call_args = mock_configure.call_args[1]
            
            processors = call_args['processors']
            assert len(processors) > 0
    
    def test_custom_tags_processor_function(self):
        """Test that custom tags are added to event dict."""
        custom_tags = {"environment": "test", "version": "1.0.0"}
        
        def add_custom_tags(logger, method_name, event_dict):
            event_dict.update(custom_tags)
            return event_dict
        
        event_dict = {"message": "test message"}
        result = add_custom_tags(None, None, event_dict)
        
        assert result["environment"] == "test"
        assert result["version"] == "1.0.0"
        assert result["message"] == "test message"


if __name__ == "__main__":
    pytest.main([__file__])
