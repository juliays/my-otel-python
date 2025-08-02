"""
Concrete implementations of exporter factories.
"""

import logging
from typing import Optional, Any
from .interfaces import TraceExporterFactory, MetricExporterFactory, LogExporterFactory
from .exporters import ExporterConfig, ExporterType


class ConsoleTraceExporterFactory(TraceExporterFactory):
    """Factory for console trace exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.CONSOLE
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        from opentelemetry.sdk.trace.export import ConsoleSpanExporter
        return ConsoleSpanExporter()


class AppInsightsTraceExporterFactory(TraceExporterFactory):
    """Factory for Azure Application Insights trace exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.APP_INSIGHTS
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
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
            logging.getLogger(__name__).warning(
                "Azure Monitor exporter not available. Install azure-monitor-opentelemetry-exporter"
            )
        return None


class DatadogTraceExporterFactory(TraceExporterFactory):
    """Factory for Datadog trace exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.DATADOG
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        try:
            from opentelemetry.exporter.datadog import DatadogExporter
            
            return DatadogExporter(
                agent_url=f"https://trace-agent.{config.site or 'datadoghq.com'}",
                service=config.service,
                env=config.env,
                version=config.version,
                tags={
                    "dd.api_key": config.api_key
                }
            )
        except ImportError:
            logging.getLogger(__name__).warning(
                "Datadog exporter not available. Install with: pip install opentelemetry-manager[datadog]"
            )
        return None


class OTLPHTTPTraceExporterFactory(TraceExporterFactory):
    """Factory for OTLP HTTP trace exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.OTLP_HTTP
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        try:
            from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
            
            return OTLPSpanExporter(
                endpoint=config.endpoint,
                headers=config.headers,
                timeout=config.timeout
            )
        except ImportError:
            logging.getLogger(__name__).warning(
                "OTLP HTTP exporter not available. Install opentelemetry-exporter-otlp-proto-http"
            )
        return None


class OTLPGRPCTraceExporterFactory(TraceExporterFactory):
    """Factory for OTLP gRPC trace exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.OTLP_GRPC
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        try:
            from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
            
            return OTLPSpanExporter(
                endpoint=config.endpoint,
                headers=config.headers,
                timeout=config.timeout
            )
        except ImportError:
            logging.getLogger(__name__).warning(
                "OTLP gRPC exporter not available. Install opentelemetry-exporter-otlp-proto-grpc"
            )
        return None


class JaegerTraceExporterFactory(TraceExporterFactory):
    """Factory for Jaeger trace exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.JAEGER
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        try:
            from opentelemetry.exporter.jaeger.thrift import JaegerExporter
            
            return JaegerExporter(
                agent_host_name=config.endpoint or "localhost",
                agent_port=14268
            )
        except ImportError:
            logging.getLogger(__name__).warning(
                "Jaeger exporter not available. Install opentelemetry-exporter-jaeger"
            )
        return None


class ConsoleMetricExporterFactory(MetricExporterFactory):
    """Factory for console metric exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.CONSOLE
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        from opentelemetry.sdk.metrics.export import ConsoleMetricExporter
        return ConsoleMetricExporter()


class AppInsightsMetricExporterFactory(MetricExporterFactory):
    """Factory for Azure Application Insights metric exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.APP_INSIGHTS
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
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
            logging.getLogger(__name__).warning(
                "Azure Monitor metric exporter not available"
            )
        return None


class OTLPHTTPMetricExporterFactory(MetricExporterFactory):
    """Factory for OTLP HTTP metric exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.OTLP_HTTP
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        try:
            from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
            
            return OTLPMetricExporter(
                endpoint=config.endpoint,
                headers=config.headers,
                timeout=config.timeout
            )
        except ImportError:
            logging.getLogger(__name__).warning(
                "OTLP HTTP metric exporter not available"
            )
        return None


class OTLPGRPCMetricExporterFactory(MetricExporterFactory):
    """Factory for OTLP gRPC metric exporters."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return config.exporter_type == ExporterType.OTLP_GRPC
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        try:
            from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
            
            return OTLPMetricExporter(
                endpoint=config.endpoint,
                headers=config.headers,
                timeout=config.timeout
            )
        except ImportError:
            logging.getLogger(__name__).warning(
                "OTLP gRPC metric exporter not available"
            )
        return None


class ExporterFactoryRegistry:
    """Registry for managing exporter factories."""
    
    def __init__(self):
        self.trace_factories = [
            ConsoleTraceExporterFactory(),
            AppInsightsTraceExporterFactory(),
            DatadogTraceExporterFactory(),
            OTLPHTTPTraceExporterFactory(),
            OTLPGRPCTraceExporterFactory(),
            JaegerTraceExporterFactory(),
        ]
        
        self.metric_factories = [
            ConsoleMetricExporterFactory(),
            AppInsightsMetricExporterFactory(),
            OTLPHTTPMetricExporterFactory(),
            OTLPGRPCMetricExporterFactory(),
        ]
    
    def create_trace_exporter(self, config: ExporterConfig) -> Optional[Any]:
        """Create a trace exporter using registered factories."""
        for factory in self.trace_factories:
            if factory.supports_config(config):
                return factory.create_exporter(config)
        return None
    
    def create_metric_exporter(self, config: ExporterConfig) -> Optional[Any]:
        """Create a metric exporter using registered factories."""
        for factory in self.metric_factories:
            if factory.supports_config(config):
                return factory.create_exporter(config)
        return None
    
    def register_trace_factory(self, factory: TraceExporterFactory):
        """Register a new trace exporter factory."""
        self.trace_factories.append(factory)
    
    def register_metric_factory(self, factory: MetricExporterFactory):
        """Register a new metric exporter factory."""
        self.metric_factories.append(factory)
