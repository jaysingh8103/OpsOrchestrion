"""FastAPI application for event ingestion and orchestration."""

from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

from fastapi import FastAPI, HTTPException, BackgroundTasks, Header
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

from opsorchestrion.core.config import settings
from opsorchestrion.core.logger import get_logger
from opsorchestrion.core.observability import CorrelationContext
from opsorchestrion.api.router import event_router
from opsorchestrion.models.events import (
    IncomingEvent,
    ApprovalResponse,
    EventType,
)

logger = get_logger(__name__)

# Prometheus metrics
event_counter = Counter(
    "opsorchestrion_events_total",
    "Total number of events received",
    ["event_type", "source"],
)
event_duration = Histogram(
    "opsorchestrion_event_duration_seconds",
    "Event processing duration",
    ["event_type"],
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager."""
    logger.info("starting_application", version=settings.app_version)
    yield
    logger.info("shutting_down_application")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Hybrid AI-Driven DevOps Platform",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
    }


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/metrics")
async def metrics() -> Response:
    """Prometheus metrics endpoint."""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


@app.post("/api/v1/events")
async def ingest_event(
    event: IncomingEvent,
    background_tasks: BackgroundTasks,
    x_correlation_id: str | None = Header(None),
) -> dict[str, Any]:
    """
    Ingest events from n8n and route to appropriate flow.
    
    Args:
        event: Incoming event from external system
        background_tasks: FastAPI background tasks
        x_correlation_id: Optional correlation ID from caller
        
    Returns:
        Event acknowledgment with correlation ID
    """
    # Set up correlation context
    correlation_id = x_correlation_id or CorrelationContext.generate_id()
    CorrelationContext.set_id(correlation_id)
    
    logger.info(
        "event_received",
        event_type=event.event_type.value,
        source=event.source.value,
        environment=event.environment.value,
        correlation_id=correlation_id,
    )
    
    # Update metrics
    event_counter.labels(
        event_type=event.event_type.value,
        source=event.source.value,
    ).inc()
    
    # Validate event type is supported
    if not event_router.is_supported(event.event_type):
        logger.warning(
            "unsupported_event_type",
            event_type=event.event_type.value,
            correlation_id=correlation_id,
        )
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported event type: {event.event_type.value}",
        )
    
    # Route to appropriate flow
    background_tasks.add_task(process_event, event, correlation_id)
    
    return {
        "status": "accepted",
        "message": "Event queued for processing",
        "event_type": event.event_type.value,
        "correlation_id": correlation_id,
    }


async def process_event(event: IncomingEvent, correlation_id: str) -> None:
    """Process event using appropriate flow."""
    CorrelationContext.set_id(correlation_id)
    
    try:
        logger.info(
            "processing_event",
            event_type=event.event_type.value,
            correlation_id=correlation_id,
        )
        
        with event_duration.labels(event_type=event.event_type.value).time():
            # Get flow class from router
            flow_class = event_router.route(event)
            
            # Instantiate and execute flow
            flow = flow_class()
            result = flow.kickoff(inputs={"incoming_event": event})
        
        logger.info(
            "event_processed",
            event_type=event.event_type.value,
            correlation_id=correlation_id,
            result=result,
        )
        
    except Exception as e:
        logger.error(
            "event_processing_failed",
            event_type=event.event_type.value,
            correlation_id=correlation_id,
            error=str(e),
            exc_info=True,
        )


@app.post("/api/v1/approvals")
async def handle_approval(
    approval: ApprovalResponse,
    background_tasks: BackgroundTasks,
) -> dict[str, str]:
    """
    Handle approval responses from human operators (via n8n/Slack).
    
    Args:
        approval: Approval decision
        background_tasks: FastAPI background tasks
        
    Returns:
        Acknowledgment
    """
    logger.info(
        "approval_received",
        event_id=approval.event_id,
        approved=approval.approved,
        approver=approval.approver,
    )
    
    if approval.approved:
        # Resume flow execution
        background_tasks.add_task(resume_flow_execution, approval.event_id)
        message = "Approval granted - resuming execution"
    else:
        message = "Approval denied - flow cancelled"
    
    return {
        "status": "acknowledged",
        "message": message,
        "event_id": approval.event_id,
    }


async def resume_flow_execution(event_id: str) -> None:
    """Resume flow execution after approval."""
    try:
        logger.info("resuming_flow_execution", event_id=event_id)
        
        # In a production system, this would:
        # 1. Retrieve the paused flow state
        # 2. Resume execution from the approval point
        # 3. Continue with the remaining steps
        
        logger.info("flow_execution_resumed", event_id=event_id)
        
    except Exception as e:
        logger.error("flow_resume_failed", event_id=event_id, error=str(e))


@app.get("/api/v1/events/{event_id}")
async def get_event_status(event_id: str) -> dict[str, Any]:
    """
    Get status of a specific event.
    
    Args:
        event_id: Event identifier
        
    Returns:
        Event status and details
    """
    # In production, retrieve from database
    return {
        "event_id": event_id,
        "status": "processing",
        "message": "Event status retrieval not yet implemented",
    }


@app.get("/api/v1/stats")
async def get_statistics() -> dict[str, Any]:
    """
    Get platform statistics and metrics.
    
    Returns:
        Platform statistics
    """
    return {
        "total_events_processed": "N/A",
        "success_rate": "N/A",
        "average_resolution_time": "N/A",
        "message": "Statistics endpoint not yet fully implemented",
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "opsorchestrion.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
    )
