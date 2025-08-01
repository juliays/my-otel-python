# OpenTelemetry Manager

A Python library that provides a simplified interface for OpenTelemetry integration with configurable exporters for console, Azure Application Insights, and Datadog.

## Features

- **Unified TelemetryManager**: Single class to manage logging, distributed tracing, and metrics
- **Multiple Exporters**: Support for console, Azure Application Insights, Datadog, OTLP, Jaeger, and Zipkin
- **Distributed Tracing**: Built-in support for trace context propagation and span linking
- **Metrics Collection**: Easy-to-use metrics API with various exporter options
- **Logging Integration**: Automatic correlation of logs with traces
- **Flexible Configuration**: Easy setup with configuration objects

## Installation

```bash
pip install opentelemetry-manager
```

## Quick Start

### Basic Usage

```python
from telemetry_manager import TelemetryManager, create_console_config

# Initialize the telemetry manager
manager = TelemetryManager(
    service_name="my-service",
    service_version="1.0.0"
)

# Configure console exporter
manager.configure_exporters([create_console_config()])

# Get logger with trace correlation
logger = manager.get_logger()
logger.info("Application started")

# Create traces
with manager.start_span("my-operation") as span:
    span.set_attribute("user.id", "12345")
    logger.info("Processing user request")
    
    # Your business logic here
    result = process_request()
    
    span.set_attribute("result.count", len(result))

# Get metrics
meter = manager.get_meter()
counter = meter.create_counter("requests_total")
counter.add(1, {"endpoint": "/api/users"})
```

### Azure Application Insights

```python
from telemetry_manager import TelemetryManager, create_app_insights_config

manager = TelemetryManager(service_name="my-service")

# Configure App Insights exporter
config = create_app_insights_config(
    connection_string="InstrumentationKey=your-key;IngestionEndpoint=https://..."
)
manager.configure_exporters([config])

logger = manager.get_logger()
logger.info("This will appear in Application Insights")
```

### Datadog

```python
from telemetry_manager import TelemetryManager, create_datadog_config

manager = TelemetryManager(service_name="my-service")

# Configure Datadog exporter
config = create_datadog_config(
    api_key="your-datadog-api-key",
    site="datadoghq.com",
    service="my-service",
    env="production"
)
manager.configure_exporters([config])

with manager.start_span("database-query") as span:
    span.set_attribute("db.statement", "SELECT * FROM users")
    # Database operation here
```

### Multiple Exporters

```python
from telemetry_manager import (
    TelemetryManager, 
    create_console_config,
    create_app_insights_config,
    create_datadog_config
)

manager = TelemetryManager(service_name="my-service")

# Configure multiple exporters
configs = [
    create_console_config(),
    create_app_insights_config(connection_string="..."),
    create_datadog_config(api_key="...", service="my-service")
]
manager.configure_exporters(configs)
```

### Distributed Tracing

```python
# Service A - Create a span and propagate context
with manager.start_span("service-a-operation") as span:
    # Inject context into HTTP headers
    headers = {}
    manager.inject_context(headers)
    
    # Make HTTP request with headers
    response = requests.post("http://service-b/api", headers=headers)

# Service B - Extract context and create linked span
def handle_request(request_headers):
    # Extract context from headers
    manager.extract_context(request_headers)
    
    # Create span that will be linked to the parent
    with manager.start_span("service-b-operation") as span:
        # This span is now part of the distributed trace
        process_request()
```

### Custom Span Links

```python
# Get current trace information
trace_id = manager.get_current_trace_id()
span_id = manager.get_current_span_id()

# Later, create a span with a link to the previous span
link = manager.create_span_link(trace_id, span_id, {"link.type": "follows_from"})

with manager.start_span("async-operation", links=[link]) as span:
    # This span is linked to the previous operation
    handle_async_work()
```

## Configuration Options

### Console Exporter

```python
from telemetry_manager import create_console_config

config = create_console_config()
```

### Azure Application Insights

```python
from telemetry_manager import create_app_insights_config

# Using connection string (recommended)
config = create_app_insights_config(
    connection_string="InstrumentationKey=...;IngestionEndpoint=..."
)

# Using instrumentation key (legacy)
config = create_app_insights_config(
    instrumentation_key="your-instrumentation-key"
)
```

### Datadog

```python
from telemetry_manager import create_datadog_config

config = create_datadog_config(
    api_key="your-api-key",
    site="datadoghq.com",  # or "datadoghq.eu", "us3.datadoghq.com", etc.
    service="my-service",
    env="production",
    version="1.0.0"
)
```

### OTLP (OpenTelemetry Protocol)

```python
from telemetry_manager import create_otlp_config

# HTTP endpoint
config = create_otlp_config(
    endpoint="http://localhost:4318/v1/traces",
    headers={"Authorization": "Bearer your-token"}
)

# gRPC endpoint
config = create_otlp_config(
    endpoint="http://localhost:4317",
    use_grpc=True
)
```

## Advanced Usage

### Custom Resource Attributes

```python
manager = TelemetryManager(
    service_name="my-service",
    service_version="1.0.0",
    service_namespace="production",
    resource_attributes={
        "deployment.environment": "production",
        "service.instance.id": "instance-123",
        "cloud.provider": "aws",
        "cloud.region": "us-east-1"
    }
)
```

### Metrics

```python
# Get meter
meter = manager.get_meter()

# Create different types of metrics
counter = meter.create_counter(
    name="http_requests_total",
    description="Total HTTP requests",
    unit="1"
)

histogram = meter.create_histogram(
    name="http_request_duration",
    description="HTTP request duration",
    unit="ms"
)

gauge = meter.create_up_down_counter(
    name="active_connections",
    description="Active connections",
    unit="1"
)

# Use metrics
counter.add(1, {"method": "GET", "status": "200"})
histogram.record(150.5, {"method": "POST", "endpoint": "/api/users"})
gauge.add(1)  # Connection opened
gauge.add(-1)  # Connection closed
```

### Cleanup

```python
# Always shutdown when your application exits
manager.shutdown()
```

## Environment Variables

The library respects standard OpenTelemetry environment variables:

- `OTEL_SERVICE_NAME`: Service name
- `OTEL_SERVICE_VERSION`: Service version
- `OTEL_RESOURCE_ATTRIBUTES`: Additional resource attributes
- `OTEL_EXPORTER_OTLP_ENDPOINT`: OTLP endpoint
- `OTEL_EXPORTER_OTLP_HEADERS`: OTLP headers

## Requirements

- Python 3.8+
- OpenTelemetry SDK and API packages
- Optional: Azure Monitor exporter for Application Insights
- Optional: Datadog exporter for Datadog integration

## License

MIT License - see LICENSE file for details.
