"""
Example demonstrating structured logging with OpenTelemetry integration.
"""

import time
from telemetry_manager import TelemetryManager, create_console_config


def main():
    manager = TelemetryManager(
        service_name="structured-logging-demo",
        service_version="1.0.0",
        custom_tags={
            "environment": "development",
            "service_type": "web_api"
        },
        enable_structured_logging=True
    )
    
    manager.configure_exporters([create_console_config()])
    
    logger = manager.get_logger(tags={"component": "auth"})
    
    logger.info("Application starting", startup_time=time.time())
    
    with manager.start_span("user_authentication", tags={"auth_method": "oauth"}) as span:
        user_id = "user_12345"
        span.set_attribute("user.id", user_id)
        
        logger.info("User login attempt", user_id=user_id, method="oauth")
        
        time.sleep(0.1)
        
        logger.info("User authenticated successfully", 
                   user_id=user_id, 
                   session_id="sess_abc123",
                   login_duration_ms=100)
    
    with manager.start_span("api_request", tags={"endpoint": "/api/users"}) as span:
        span.set_attribute("http.method", "GET")
        span.set_attribute("http.url", "/api/users")
        
        logger.info("Processing API request", 
                   method="GET", 
                   endpoint="/api/users",
                   user_id="user_12345")
        
        time.sleep(0.05)
        
        logger.info("API request completed",
                   method="GET",
                   endpoint="/api/users", 
                   status_code=200,
                   response_time_ms=50)
    
    logger.info("Application shutting down")
    manager.shutdown()


if __name__ == "__main__":
    main()
