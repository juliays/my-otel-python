"""
Basic example of using the TelemetryManager with structured logging and custom tags.
"""

import time
import random
from telemetry_manager import TelemetryManager, create_console_config


def main():
    manager = TelemetryManager(
        service_name="example-service",
        service_version="1.0.0",
        resource_attributes={
            "environment": "development",
            "team": "platform"
        },
        custom_tags={
            "application": "demo",
            "region": "us-west-2"
        },
        enable_structured_logging=True
    )
    
    manager.configure_exporters([create_console_config()])
    
    logger = manager.get_logger(tags={"component": "main"})
    meter = manager.get_meter(tags={"component": "metrics"})
    
    request_counter = meter.create_counter(
        name="requests_total",
        description="Total requests processed"
    )
    
    request_duration = meter.create_histogram(
        name="request_duration_ms",
        description="Request duration in milliseconds"
    )
    
    logger.info("Application started")
    
    for i in range(5):
        with manager.start_span(
            "process_request", 
            tags={"request_id": f"req_{i}", "operation": "demo"}
        ) as span:
            user_id = f"user_{i}"
            span.set_attribute("user.id", user_id)
            span.set_attribute("request.number", i)
            
            logger.info("Processing request", request_id=f"req_{i}", user_id=user_id)
            
            duration = random.uniform(100, 500)
            time.sleep(duration / 1000)  # Convert to seconds
            
            request_counter.add(1, {"user_type": "premium" if i % 2 == 0 else "standard"})
            request_duration.record(duration, {"status": "success"})
            
            span.set_attribute("duration_ms", duration)
            logger.info("Request completed", request_id=f"req_{i}", duration_ms=duration)
    
    logger.info("Application finished")
    
    manager.shutdown()


if __name__ == "__main__":
    main()
