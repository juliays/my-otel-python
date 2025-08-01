"""
Example of distributed tracing with the TelemetryManager.
"""

import time
import requests
from telemetry_manager import TelemetryManager, create_console_config


def simulate_service_a():
    """Simulate Service A making a request to Service B."""
    manager = TelemetryManager(service_name="service-a")
    manager.configure_exporters([create_console_config()])
    
    logger = manager.get_logger()
    
    with manager.start_span("service_a_operation") as span:
        span.set_attribute("operation.type", "user_request")
        logger.info("Service A: Processing user request")
        
        trace_id = manager.get_current_trace_id()
        span_id = manager.get_current_span_id()
        
        headers = {}
        manager.inject_context(headers)
        
        logger.info(f"Service A: Trace ID: {trace_id}")
        logger.info(f"Service A: Propagating context: {headers}")
        
        simulate_service_b(headers, trace_id, span_id)
        
        span.set_attribute("result", "success")
        logger.info("Service A: Request completed")
    
    manager.shutdown()


def simulate_service_b(incoming_headers, parent_trace_id, parent_span_id):
    """Simulate Service B receiving a request from Service A."""
    manager = TelemetryManager(service_name="service-b")
    manager.configure_exporters([create_console_config()])
    
    logger = manager.get_logger()
    
    manager.extract_context(incoming_headers)
    
    with manager.start_span("service_b_operation") as span:
        span.set_attribute("operation.type", "data_processing")
        logger.info("Service B: Received request from Service A")
        
        current_trace_id = manager.get_current_trace_id()
        logger.info(f"Service B: Current trace ID: {current_trace_id}")
        
        time.sleep(0.1)
        
        link = manager.create_span_link(
            parent_trace_id, 
            parent_span_id,
            {"link.type": "child_of"}
        )
        
        with manager.start_span("database_query", links=[link]) as db_span:
            db_span.set_attribute("db.system", "postgresql")
            db_span.set_attribute("db.statement", "SELECT * FROM users")
            logger.info("Service B: Executing database query")
            time.sleep(0.05)
        
        span.set_attribute("records_processed", 42)
        logger.info("Service B: Request processed successfully")
    
    manager.shutdown()


def main():
    print("=== Distributed Tracing Example ===")
    print("This example simulates two services communicating with distributed tracing")
    print()
    
    simulate_service_a()


if __name__ == "__main__":
    main()
