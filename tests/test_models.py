"""Unit tests for event models."""

import pytest
from datetime import datetime

from opsorchestrion.models.events import (
    IncomingEvent,
    ProcessedEvent,
    EventType,
    EventSource,
    Environment,
    EventStatus,
)


class TestEventModels:
    """Test event models."""

    def test_incoming_event_creation(self):
        """Test creating an incoming event."""
        event = IncomingEvent(
            event_type=EventType.CI_FAILURE,
            source=EventSource.JENKINS,
            repo="backend-service",
            environment=Environment.STAGING,
            logs="Build failed",
            error_message="Missing dependency",
        )
        
        assert event.event_type == EventType.CI_FAILURE
        assert event.source == EventSource.JENKINS
        assert event.repo == "backend-service"
        assert event.environment == Environment.STAGING
        assert isinstance(event.timestamp, datetime)

    def test_processed_event_creation(self):
        """Test creating a processed event."""
        event = ProcessedEvent(
            event_id="test-123",
            event_type=EventType.INFRA_DRIFT,
            source=EventSource.TERRAFORM,
            environment=Environment.PRODUCTION,
            status=EventStatus.ANALYZING,
        )
        
        assert event.event_id == "test-123"
        assert event.status == EventStatus.ANALYZING
        assert isinstance(event.created_at, datetime)
        assert isinstance(event.updated_at, datetime)

    def test_event_metadata_defaults(self):
        """Test event metadata defaults to empty dict."""
        event = IncomingEvent(
            event_type=EventType.CI_FAILURE,
            source=EventSource.JENKINS,
        )
        
        assert event.metadata == {}

    def test_event_serialization(self):
        """Test event can be serialized to dict."""
        event = IncomingEvent(
            event_type=EventType.CI_FAILURE,
            source=EventSource.JENKINS,
            repo="test-repo",
            environment=Environment.DEVELOPMENT,
        )
        
        event_dict = event.model_dump()
        
        assert event_dict["event_type"] == "ci_failure"
        assert event_dict["source"] == "jenkins"
        assert event_dict["repo"] == "test-repo"
