"""Event router for mapping event types to flows."""

from typing import Type

from opsorchestrion.core.logger import get_logger
from opsorchestrion.models.events import EventType, IncomingEvent
from opsorchestrion.flows.ci_failure_flow import CIFailureFlow
from opsorchestrion.flows.infra_drift_flow import InfraDriftFlow

logger = get_logger(__name__)


class EventRouter:
    """
    Routes incoming events to appropriate CrewAI flows.
    
    Responsibilities:
    - Map event types to flow classes
    - Validate event compatibility
    - Provide flow discovery
    """

    def __init__(self) -> None:
        """Initialize event router with flow mappings."""
        self._flow_registry: dict[EventType, Type] = {
            EventType.CI_FAILURE: CIFailureFlow,
            EventType.INFRA_DRIFT: InfraDriftFlow,
            # Add more mappings as flows are implemented
            # EventType.SECURITY_ALERT: SecurityAlertFlow,
            # EventType.DEPLOYMENT_FAILED: DeploymentFailureFlow,
        }

    def route(self, event: IncomingEvent) -> Type:
        """
        Route event to appropriate flow class.
        
        Args:
            event: Incoming event to route
            
        Returns:
            Flow class to handle the event
            
        Raises:
            ValueError: If no flow registered for event type
        """
        flow_class = self._flow_registry.get(event.event_type)
        
        if not flow_class:
            logger.error(
                "no_flow_registered",
                event_type=event.event_type.value,
                available_types=[et.value for et in self._flow_registry.keys()],
            )
            raise ValueError(
                f"No flow registered for event type: {event.event_type.value}"
            )
        
        logger.info(
            "event_routed",
            event_type=event.event_type.value,
            flow_class=flow_class.__name__,
        )
        
        return flow_class

    def register_flow(self, event_type: EventType, flow_class: Type) -> None:
        """
        Register a new flow for an event type.
        
        Args:
            event_type: Event type to register
            flow_class: Flow class to handle the event
        """
        self._flow_registry[event_type] = flow_class
        logger.info(
            "flow_registered",
            event_type=event_type.value,
            flow_class=flow_class.__name__,
        )

    def get_supported_events(self) -> list[EventType]:
        """Get list of supported event types."""
        return list(self._flow_registry.keys())

    def is_supported(self, event_type: EventType) -> bool:
        """Check if event type is supported."""
        return event_type in self._flow_registry


# Global router instance
event_router = EventRouter()
