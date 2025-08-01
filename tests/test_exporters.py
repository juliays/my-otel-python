"""
Tests for exporter configurations.
"""

import pytest
from telemetry_manager.exporters import (
    ExporterType, ExporterConfig, 
    create_console_config, create_app_insights_config, 
    create_datadog_config, create_otlp_config
)


class TestExporterConfig:
    
    def test_console_config(self):
        """Test console exporter configuration."""
        config = create_console_config()
        assert config.exporter_type == ExporterType.CONSOLE
        assert config.endpoint is None
    
    def test_app_insights_config_with_connection_string(self):
        """Test App Insights config with connection string."""
        conn_str = "InstrumentationKey=test-key;IngestionEndpoint=https://test.com"
        config = create_app_insights_config(connection_string=conn_str)
        
        assert config.exporter_type == ExporterType.APP_INSIGHTS
        assert config.connection_string == conn_str
    
    def test_app_insights_config_with_instrumentation_key(self):
        """Test App Insights config with instrumentation key."""
        key = "test-instrumentation-key"
        config = create_app_insights_config(instrumentation_key=key)
        
        assert config.exporter_type == ExporterType.APP_INSIGHTS
        assert config.instrumentation_key == key
    
    def test_app_insights_config_validation_error(self):
        """Test App Insights config validation."""
        with pytest.raises(ValueError, match="requires either connection_string or instrumentation_key"):
            ExporterConfig(exporter_type=ExporterType.APP_INSIGHTS)
    
    def test_datadog_config(self):
        """Test Datadog exporter configuration."""
        config = create_datadog_config(
            api_key="test-api-key",
            site="datadoghq.eu",
            service="test-service",
            env="production"
        )
        
        assert config.exporter_type == ExporterType.DATADOG
        assert config.api_key == "test-api-key"
        assert config.site == "datadoghq.eu"
        assert config.service == "test-service"
        assert config.env == "production"
    
    def test_datadog_config_validation_error(self):
        """Test Datadog config validation."""
        with pytest.raises(ValueError, match="requires api_key"):
            ExporterConfig(exporter_type=ExporterType.DATADOG)
    
    def test_otlp_http_config(self):
        """Test OTLP HTTP exporter configuration."""
        config = create_otlp_config(
            endpoint="http://localhost:4318/v1/traces",
            headers={"Authorization": "Bearer token"}
        )
        
        assert config.exporter_type == ExporterType.OTLP_HTTP
        assert config.endpoint == "http://localhost:4318/v1/traces"
        assert config.headers == {"Authorization": "Bearer token"}
    
    def test_otlp_grpc_config(self):
        """Test OTLP gRPC exporter configuration."""
        config = create_otlp_config(
            endpoint="http://localhost:4317",
            use_grpc=True
        )
        
        assert config.exporter_type == ExporterType.OTLP_GRPC
        assert config.endpoint == "http://localhost:4317"
    
    def test_otlp_config_validation_error(self):
        """Test OTLP config validation."""
        with pytest.raises(ValueError, match="requires endpoint"):
            ExporterConfig(exporter_type=ExporterType.OTLP_HTTP)
