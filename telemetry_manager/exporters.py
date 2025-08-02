"""
Exporter configurations and types for OpenTelemetry Manager.
"""

from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass


class ExporterType(Enum):
    """Supported exporter types."""
    CONSOLE = "console"
    APP_INSIGHTS = "app_insights"
    DATADOG = "datadog"
    OTLP_HTTP = "otlp_http"
    OTLP_GRPC = "otlp_grpc"
    JAEGER = "jaeger"
    ZIPKIN = "zipkin"


@dataclass
class ExporterConfig:
    """Configuration for telemetry exporters."""
    
    exporter_type: ExporterType
    endpoint: Optional[str] = None
    headers: Optional[Dict[str, str]] = None
    timeout: Optional[int] = None
    
    connection_string: Optional[str] = None
    instrumentation_key: Optional[str] = None
    
    api_key: Optional[str] = None
    site: Optional[str] = None
    service: Optional[str] = None
    env: Optional[str] = None
    version: Optional[str] = None
    
    extra_config: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if self.exporter_type == ExporterType.APP_INSIGHTS:
            if not self.connection_string and not self.instrumentation_key:
                raise ValueError(
                    "App Insights exporter requires either connection_string or instrumentation_key"
                )
        
        elif self.exporter_type == ExporterType.DATADOG:
            if not self.api_key:
                raise ValueError("Datadog exporter requires api_key")
        
        elif self.exporter_type in [ExporterType.OTLP_HTTP, ExporterType.OTLP_GRPC]:
            if not self.endpoint:
                raise ValueError(f"{self.exporter_type.value} exporter requires endpoint")


def create_console_config() -> ExporterConfig:
    """Create a console exporter configuration."""
    return ExporterConfig(exporter_type=ExporterType.CONSOLE)


def create_app_insights_config(
    connection_string: Optional[str] = None,
    instrumentation_key: Optional[str] = None
) -> ExporterConfig:
    """Create an Azure Application Insights exporter configuration."""
    return ExporterConfig(
        exporter_type=ExporterType.APP_INSIGHTS,
        connection_string=connection_string,
        instrumentation_key=instrumentation_key
    )


def create_datadog_config(
    api_key: str,
    site: str = "datadoghq.com",
    service: Optional[str] = None,
    env: Optional[str] = None,
    version: Optional[str] = None
) -> ExporterConfig:
    """Create a Datadog exporter configuration."""
    return ExporterConfig(
        exporter_type=ExporterType.DATADOG,
        api_key=api_key,
        site=site,
        service=service,
        env=env,
        version=version
    )


def create_otlp_config(
    endpoint: str,
    headers: Optional[Dict[str, str]] = None,
    use_grpc: bool = False
) -> ExporterConfig:
    """Create an OTLP exporter configuration."""
    exporter_type = ExporterType.OTLP_GRPC if use_grpc else ExporterType.OTLP_HTTP
    return ExporterConfig(
        exporter_type=exporter_type,
        endpoint=endpoint,
        headers=headers
    )
