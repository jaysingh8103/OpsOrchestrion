"""Event models and schemas."""

from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class EventType(str, Enum):
    """Supported event types."""

    CI_FAILURE = "ci_failure"
    INFRA_DRIFT = "infra_drift"
    SECURITY_ALERT = "security_alert"
    DEPLOYMENT_FAILED = "deployment_failed"
    RESOURCE_THRESHOLD = "resource_threshold"
    CUSTOM = "custom"


class EventSource(str, Enum):
    """Event source systems."""

    JENKINS = "jenkins"
    GITHUB_ACTIONS = "github_actions"
    TERRAFORM = "terraform"
    KUBERNETES = "kubernetes"
    CLOUDWATCH = "cloudwatch"
    PROMETHEUS = "prometheus"
    DATADOG = "datadog"
    CUSTOM = "custom"


class Environment(str, Enum):
    """Deployment environments."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    QA = "qa"


class EventStatus(str, Enum):
    """Event processing status."""

    RECEIVED = "received"
    ANALYZING = "analyzing"
    WAIT_APPROVAL = "wait_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTING = "executing"
    VERIFYING = "verifying"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class IncomingEvent(BaseModel):
    """Event received from external systems via n8n."""

    event_type: EventType
    source: EventSource
    repo: str | None = None
    environment: Environment = Environment.STAGING
    logs: str | None = None
    error_message: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ProcessedEvent(BaseModel):
    """Event after initial processing and enrichment."""

    event_id: str
    event_type: EventType
    source: EventSource
    repo: str | None = None
    environment: Environment
    status: EventStatus
    logs: str | None = None
    error_message: str | None = None
    root_cause: str | None = None
    severity: str | None = None
    risk_score: int | None = None
    recommended_action: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ApprovalRequest(BaseModel):
    """Approval request sent to n8n."""

    event_id: str
    event_type: EventType
    environment: Environment
    risk_score: int
    root_cause: str
    recommended_action: str
    estimated_impact: str
    requires_approval: bool
    metadata: dict[str, Any] = Field(default_factory=dict)


class ApprovalResponse(BaseModel):
    """Approval response from human operator."""

    event_id: str
    approved: bool
    approver: str
    comments: str | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ExecutionResult(BaseModel):
    """Result of tool execution."""

    event_id: str
    success: bool
    action_taken: str
    output: str | None = None
    error: str | None = None
    verification_passed: bool | None = None
    duration_seconds: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
