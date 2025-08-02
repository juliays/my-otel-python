"""
Example using multiple exporters (console + OTLP).
"""

import time
import os
from telemetry_manager import (
    TelemetryManager, 
    create_console_config,
    create_otlp_config,
    create_app_insights_config
)


def main():
    manager = TelemetryManager(
        service_name="multi-exporter-example",
        service_version="1.0.0"
    )
    
    configs = [
        create_console_config(),
    ]
    
    otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    if otlp_endpoint:
        configs.append(create_otlp_config(endpoint=otlp_endpoint))
        print(f"Added OTLP exporter: {otlp_endpoint}")
    
    app_insights_conn = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
    if app_insights_conn:
        configs.append(create_app_insights_config(connection_string=app_insights_conn))
        print("Added Application Insights exporter")
    
    manager.configure_exporters(configs)
    
    logger = manager.get_logger()
    meter = manager.get_meter()
    
    operation_counter = meter.create_counter(
        name="operations_total",
        description="Total operations performed"
    )
    
    logger.info("Multi-exporter example started")
    
    for i in range(3):
        with manager.start_span(f"operation_{i}") as span:
            span.set_attribute("operation.id", i)
            span.set_attribute("operation.type", "example")
            
            logger.info(f"Executing operation {i}")
            
            time.sleep(0.1)
            
            operation_counter.add(1, {"operation_type": "example"})
            
            span.set_attribute("status", "completed")
    
    logger.info("Multi-exporter example completed")
    
    manager.shutdown()


if __name__ == "__main__":
    main()
