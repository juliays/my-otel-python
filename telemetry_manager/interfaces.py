"""
Abstract interfaces for OpenTelemetry exporters.
"""

from abc import ABC, abstractmethod
from typing import Optional, Any
from .exporters import ExporterConfig


class TraceExporterFactory(ABC):
    """Abstract factory for creating trace exporters."""
    
    @abstractmethod
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        """Create a trace exporter based on configuration."""
        pass
    
    @abstractmethod
    def supports_config(self, config: ExporterConfig) -> bool:
        """Check if this factory supports the given configuration."""
        pass


class MetricExporterFactory(ABC):
    """Abstract factory for creating metric exporters."""
    
    @abstractmethod
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        """Create a metric exporter based on configuration."""
        pass
    
    @abstractmethod
    def supports_config(self, config: ExporterConfig) -> bool:
        """Check if this factory supports the given configuration."""
        pass


class LogExporterFactory(ABC):
    """Abstract factory for creating log exporters."""
    
    @abstractmethod
    def create_exporter(self, config: ExporterConfig) -> Optional[Any]:
        """Create a log exporter based on configuration."""
        pass
    
    @abstractmethod
    def supports_config(self, config: ExporterConfig) -> bool:
        """Check if this factory supports the given configuration."""
        pass
