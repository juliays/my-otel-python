"""
Tests for the exporter interfaces and factories.
"""

import pytest
from unittest.mock import Mock, patch
from telemetry_manager.interfaces import TraceExporterFactory, MetricExporterFactory, LogExporterFactory
from telemetry_manager.exporter_factories import (
    ConsoleTraceExporterFactory, 
    AppInsightsTraceExporterFactory,
    ExporterFactoryRegistry
)
from telemetry_manager.exporters import ExporterConfig, ExporterType, create_console_config, create_app_insights_config


class TestTraceExporterFactories:
    
    def test_console_trace_exporter_factory(self):
        """Test console trace exporter factory."""
        factory = ConsoleTraceExporterFactory()
        config = create_console_config()
        
        assert factory.supports_config(config) is True
        exporter = factory.create_exporter(config)
        assert exporter is not None
    
    def test_app_insights_trace_exporter_factory_supports_config(self):
        """Test App Insights trace exporter factory config support."""
        factory = AppInsightsTraceExporterFactory()
        config = create_app_insights_config("test-connection-string")
        
        assert factory.supports_config(config) is True
        
        console_config = create_console_config()
        assert factory.supports_config(console_config) is False
    
    def test_app_insights_trace_exporter_creation(self):
        """Test App Insights trace exporter creation."""
        factory = AppInsightsTraceExporterFactory()
        config = create_app_insights_config("test-connection-string")
        
        with patch('telemetry_manager.exporter_factories.logging') as mock_logging:
            exporter = factory.create_exporter(config)
            
            assert exporter is None
            mock_logging.getLogger.return_value.warning.assert_called_once()


class TestExporterFactoryRegistry:
    
    def test_registry_initialization(self):
        """Test registry initializes with default factories."""
        registry = ExporterFactoryRegistry()
        
        assert len(registry.trace_factories) > 0
        assert len(registry.metric_factories) > 0
    
    def test_create_console_trace_exporter(self):
        """Test creating console trace exporter through registry."""
        registry = ExporterFactoryRegistry()
        config = create_console_config()
        
        exporter = registry.create_trace_exporter(config)
        assert exporter is not None
    
    def test_create_console_metric_exporter(self):
        """Test creating console metric exporter through registry."""
        registry = ExporterFactoryRegistry()
        config = create_console_config()
        
        exporter = registry.create_metric_exporter(config)
        assert exporter is not None
    
    def test_register_custom_trace_factory(self):
        """Test registering custom trace factory."""
        registry = ExporterFactoryRegistry()
        initial_count = len(registry.trace_factories)
        
        custom_factory = Mock(spec=TraceExporterFactory)
        registry.register_trace_factory(custom_factory)
        
        assert len(registry.trace_factories) == initial_count + 1
        assert custom_factory in registry.trace_factories
    
    def test_register_custom_metric_factory(self):
        """Test registering custom metric factory."""
        registry = ExporterFactoryRegistry()
        initial_count = len(registry.metric_factories)
        
        custom_factory = Mock(spec=MetricExporterFactory)
        registry.register_metric_factory(custom_factory)
        
        assert len(registry.metric_factories) == initial_count + 1
        assert custom_factory in registry.metric_factories


class CustomTestTraceExporterFactory(TraceExporterFactory):
    """Test implementation of custom trace exporter factory."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.CONSOLE and hasattr(config, 'test_flag')
    
    def create_exporter(self, config: ExporterConfig):
        return Mock()


class TestCustomExporterFactory:
    
    def test_custom_factory_interface_compliance(self):
        """Test custom factory implements interface correctly."""
        factory = CustomTestTraceExporterFactory()
        
        config = ExporterConfig(exporter_type=ExporterType.CONSOLE)
        config.test_flag = True
        
        assert factory.supports_config(config) is True
        exporter = factory.create_exporter(config)
        assert exporter is not None
        
        normal_config = create_console_config()
        assert factory.supports_config(normal_config) is False


if __name__ == "__main__":
    pytest.main([__file__])
