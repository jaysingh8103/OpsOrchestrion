"""Memory store for incident learning and historical context."""

import json
from datetime import datetime, timedelta
from typing import Any
import redis

from opsorchestrion.core.config import settings
from opsorchestrion.core.logger import get_logger
from opsorchestrion.models.events import EventType

logger = get_logger(__name__)


class MemoryStore:
    """
    Persistent memory for storing incident history and learnings.
    
    Stores:
    - Root causes and resolutions
    - Success/failure patterns
    - Historical context for similar incidents
    """

    def __init__(self) -> None:
        """Initialize memory store."""
        self.redis_client = redis.from_url(
            settings.redis_url,
            decode_responses=True,
        )
        self.ttl = settings.memory_retention_days * 24 * 60 * 60  # Convert to seconds

    def store_incident(
        self,
        event_id: str,
        event_type: EventType,
        root_cause: str,
        resolution: str,
        success: bool,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Store incident details for future reference.
        
        Args:
            event_id: Unique event identifier
            event_type: Type of event
            root_cause: Identified root cause
            resolution: Action taken
            success: Whether resolution was successful
            metadata: Additional context
        """
        incident_data = {
            "event_id": event_id,
            "event_type": event_type.value,
            "root_cause": root_cause,
            "resolution": resolution,
            "success": success,
            "metadata": metadata or {},
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        # Store individual incident
        key = f"incident:{event_id}"
        self.redis_client.setex(
            key,
            self.ttl,
            json.dumps(incident_data),
        )
        
        # Add to event type index
        index_key = f"incidents:{event_type.value}"
        self.redis_client.zadd(
            index_key,
            {event_id: datetime.utcnow().timestamp()},
        )
        
        # Set expiry on index
        self.redis_client.expire(index_key, self.ttl)
        
        logger.info(
            "stored_incident",
            event_id=event_id,
            event_type=event_type.value,
            success=success,
        )

    def get_similar_incidents(
        self,
        event_type: EventType,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """
        Retrieve similar historical incidents.
        
        Args:
            event_type: Type of event to search for
            limit: Maximum number of results
            
        Returns:
            List of similar incidents
        """
        index_key = f"incidents:{event_type.value}"
        
        # Get most recent incident IDs
        incident_ids = self.redis_client.zrevrange(index_key, 0, limit - 1)
        
        incidents = []
        for event_id in incident_ids:
            key = f"incident:{event_id}"
            data = self.redis_client.get(key)
            if data:
                incidents.append(json.loads(data))
        
        logger.info(
            "retrieved_similar_incidents",
            event_type=event_type.value,
            count=len(incidents),
        )
        
        return incidents

    def get_success_rate(
        self,
        event_type: EventType,
        days: int = 30,
    ) -> float:
        """
        Calculate success rate for a given event type.
        
        Args:
            event_type: Type of event
            days: Number of days to look back
            
        Returns:
            Success rate as percentage (0-100)
        """
        cutoff = datetime.utcnow() - timedelta(days=days)
        index_key = f"incidents:{event_type.value}"
        
        # Get incidents within time range
        incident_ids = self.redis_client.zrangebyscore(
            index_key,
            cutoff.timestamp(),
            datetime.utcnow().timestamp(),
        )
        
        if not incident_ids:
            return 0.0
        
        # Count successes
        successes = 0
        total = 0
        
        for event_id in incident_ids:
            key = f"incident:{event_id}"
            data = self.redis_client.get(key)
            if data:
                incident = json.loads(data)
                total += 1
                if incident.get("success"):
                    successes += 1
        
        if total == 0:
            return 0.0
        
        success_rate = (successes / total) * 100
        
        logger.info(
            "calculated_success_rate",
            event_type=event_type.value,
            success_rate=success_rate,
            total_incidents=total,
        )
        
        return success_rate

    def get_incident(self, event_id: str) -> dict[str, Any] | None:
        """Retrieve specific incident by ID."""
        key = f"incident:{event_id}"
        data = self.redis_client.get(key)
        return json.loads(data) if data else None

    def clear_old_incidents(self, days: int = 90) -> int:
        """
        Clear incidents older than specified days.
        
        Args:
            days: Age threshold in days
            
        Returns:
            Number of incidents cleared
        """
        cutoff = datetime.utcnow() - timedelta(days=days)
        cleared = 0
        
        # Iterate through all event types
        for event_type in EventType:
            index_key = f"incidents:{event_type.value}"
            
            # Get old incident IDs
            old_ids = self.redis_client.zrangebyscore(
                index_key,
                0,
                cutoff.timestamp(),
            )
            
            # Delete incidents
            for event_id in old_ids:
                key = f"incident:{event_id}"
                self.redis_client.delete(key)
                cleared += 1
            
            # Remove from index
            self.redis_client.zremrangebyscore(
                index_key,
                0,
                cutoff.timestamp(),
            )
        
        logger.info("cleared_old_incidents", count=cleared, days=days)
        return cleared


# Global instance
memory_store = MemoryStore()
