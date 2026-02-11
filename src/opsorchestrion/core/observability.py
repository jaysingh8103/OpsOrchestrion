"""Enhanced observability with correlation IDs and tracing."""

import uuid
from contextvars import ContextVar
from typing import Any
from datetime import datetime

from opsorchestrion.core.logger import get_logger

logger = get_logger(__name__)

# Context variable for correlation ID
correlation_id_var: ContextVar[str] = ContextVar("correlation_id", default="")


class CorrelationContext:
    """
    Manages correlation IDs for distributed tracing.
    
    Enables tracking a single request across multiple services,
    flows, agents, and tools.
    """

    @staticmethod
    def generate_id() -> str:
        """Generate a new correlation ID."""
        return str(uuid.uuid4())

    @staticmethod
    def set_id(correlation_id: str) -> None:
        """
        Set correlation ID for current context.
        
        Args:
            correlation_id: Correlation ID to set
        """
        correlation_id_var.set(correlation_id)
        logger.info("correlation_id_set", correlation_id=correlation_id)

    @staticmethod
    def get_id() -> str:
        """
        Get current correlation ID.
        
        Returns:
            Current correlation ID or empty string
        """
        return correlation_id_var.get()

    @staticmethod
    def ensure_id() -> str:
        """
        Ensure correlation ID exists, creating one if needed.
        
        Returns:
            Correlation ID
        """
        current_id = correlation_id_var.get()
        if not current_id:
            current_id = CorrelationContext.generate_id()
            correlation_id_var.set(current_id)
        return current_id


class EventTrace:
    """
    Traces an event through its lifecycle.
    
    Records:
    - Event ingestion
    - Flow execution
    - Agent actions
    - Tool executions
    - Verification steps
    """

    def __init__(self, event_id: str, correlation_id: str | None = None):
        """
        Initialize event trace.
        
        Args:
            event_id: Event identifier
            correlation_id: Optional correlation ID
        """
        self.event_id = event_id
        self.correlation_id = correlation_id or CorrelationContext.ensure_id()
        self.spans: list[dict[str, Any]] = []
        self.start_time = datetime.utcnow()

    def start_span(self, name: str, **attributes: Any) -> str:
        """
        Start a new trace span.
        
        Args:
            name: Span name
            **attributes: Additional span attributes
            
        Returns:
            Span ID
        """
        span_id = str(uuid.uuid4())
        span = {
            "span_id": span_id,
            "name": name,
            "start_time": datetime.utcnow().isoformat(),
            "attributes": attributes,
            "status": "in_progress",
        }
        self.spans.append(span)
        
        logger.info(
            "span_started",
            event_id=self.event_id,
            correlation_id=self.correlation_id,
            span_id=span_id,
            span_name=name,
        )
        
        return span_id

    def end_span(
        self,
        span_id: str,
        status: str = "success",
        **attributes: Any,
    ) -> None:
        """
        End a trace span.
        
        Args:
            span_id: Span identifier
            status: Span status (success/error)
            **attributes: Additional attributes
        """
        for span in self.spans:
            if span["span_id"] == span_id:
                span["end_time"] = datetime.utcnow().isoformat()
                span["status"] = status
                span["attributes"].update(attributes)
                
                logger.info(
                    "span_ended",
                    event_id=self.event_id,
                    correlation_id=self.correlation_id,
                    span_id=span_id,
                    status=status,
                )
                break

    def get_trace_summary(self) -> dict[str, Any]:
        """
        Get trace summary.
        
        Returns:
            Trace summary with all spans
        """
        return {
            "event_id": self.event_id,
            "correlation_id": self.correlation_id,
            "start_time": self.start_time.isoformat(),
            "end_time": datetime.utcnow().isoformat(),
            "duration_seconds": (datetime.utcnow() - self.start_time).total_seconds(),
            "span_count": len(self.spans),
            "spans": self.spans,
        }


class ObservabilityMetrics:
    """
    Collects observability metrics.
    
    In production, this would integrate with:
    - Prometheus
    - OpenTelemetry
    - Datadog
    - New Relic
    """

    def __init__(self) -> None:
        """Initialize metrics collector."""
        self._metrics: dict[str, list[float]] = {}

    def record_duration(self, metric_name: str, duration: float) -> None:
        """
        Record a duration metric.
        
        Args:
            metric_name: Metric name
            duration: Duration in seconds
        """
        if metric_name not in self._metrics:
            self._metrics[metric_name] = []
        self._metrics[metric_name].append(duration)
        
        logger.info(
            "metric_recorded",
            metric_name=metric_name,
            duration=duration,
        )

    def get_average(self, metric_name: str) -> float:
        """Get average value for metric."""
        values = self._metrics.get(metric_name, [])
        return sum(values) / len(values) if values else 0.0

    def get_percentile(self, metric_name: str, percentile: int) -> float:
        """Get percentile value for metric."""
        values = sorted(self._metrics.get(metric_name, []))
        if not values:
            return 0.0
        index = int(len(values) * (percentile / 100))
        return values[min(index, len(values) - 1)]


# Global instances
observability_metrics = ObservabilityMetrics()
