"""
Example demonstrating how to create a custom exporter using the interface.
"""

from typing import Optional, Any
from telemetry_manager import TelemetryManager, TraceExporterFactory
from telemetry_manager.exporters import ExporterConfig, ExporterType


class CustomTraceExporterFactory(TraceExporterFactory):
    """Custom trace exporter factory example."""
    
    def supports_config(self, config: ExporterConfig) -> bool:
        return (config.exporter_type == ExporterType.CONSOLE and 
                hasattr(config, 'endpoint') and 
                config.endpoint == "custom://console")
    
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        from opentelemetry.sdk.trace.export import ConsoleSpanExporter
        
        class CustomConsoleExporter(ConsoleSpanExporter):
            def export(self, spans):
                print("=== CUSTOM TRACE EXPORT ===")
                for span in spans:
                    print(f"Custom Span: {span.name} - {span.get_span_context().trace_id}")
                print("=== END CUSTOM EXPORT ===")
                return super().export(spans)
        
        return CustomConsoleExporter()


def main():
    manager = TelemetryManager(
        service_name="custom-exporter-demo",
        service_version="1.0.0",
        custom_tags={
            "environment": "development",
            "custom_exporter": "true"
        }
    )
    
    custom_factory = CustomTraceExporterFactory()
    manager.register_trace_exporter_factory(custom_factory)
    
    console_config = ExporterConfig(
        exporter_type=ExporterType.CONSOLE,
        endpoint="custom://console"
    )
    
    manager.configure_exporters([console_config])
    
    logger = manager.get_logger(tags={"component": "custom_demo"})
    
    logger.info("Starting custom exporter demo")
    
    with manager.start_span("custom_operation", tags={"operation_type": "demo"}) as span:
        span.set_attribute("custom.attribute", "custom_value")
        logger.info("Executing custom operation", operation_id="op_123")
        
        with manager.start_span("nested_operation") as nested_span:
            nested_span.set_attribute("nested.level", 1)
            logger.info("Executing nested operation", nested_level=1)
    
    logger.info("Custom exporter demo completed")
    manager.shutdown()


if __name__ == "__main__":
    main()
