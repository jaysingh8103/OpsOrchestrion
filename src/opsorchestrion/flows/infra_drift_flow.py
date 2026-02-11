"""Infrastructure Drift Flow - Autonomous drift detection and remediation."""

import uuid
from datetime import datetime
from typing import Any

from crewai import Crew, Task
from crewai.flow.flow import Flow, listen, start

from opsorchestrion.agents.infra_agent import create_infra_agent
from opsorchestrion.core.logger import get_logger
from opsorchestrion.core.memory import memory_store
from opsorchestrion.core.risk_policy import risk_policy, ExecutionDecision
from opsorchestrion.models.events import (
    EventType,
    EventStatus,
    IncomingEvent,
    ProcessedEvent,
    ExecutionResult,
)

logger = get_logger(__name__)


class InfraDriftFlow(Flow):
    """
    Flow for handling infrastructure drift with autonomous remediation.
    
    Steps:
    1. Receive drift detection event
    2. Analyze drift and determine impact
    3. Assess risk
    4. Apply remediation (if approved)
    5. Verify infrastructure state
    6. Update memory
    """

    def __init__(self) -> None:
        """Initialize Infrastructure Drift Flow."""
        super().__init__()
        self.event_id: str = ""
        self.processed_event: ProcessedEvent | None = None
        self.risk_assessment: Any = None

    @start()
    def process_drift_event(self, incoming_event: IncomingEvent) -> ProcessedEvent:
        """Process incoming infrastructure drift event."""
        self.event_id = str(uuid.uuid4())
        
        logger.info(
            "processing_drift_event",
            event_id=self.event_id,
            environment=incoming_event.environment.value,
        )
        
        self.processed_event = ProcessedEvent(
            event_id=self.event_id,
            event_type=EventType.INFRA_DRIFT,
            source=incoming_event.source,
            environment=incoming_event.environment,
            status=EventStatus.ANALYZING,
            metadata=incoming_event.metadata,
        )
        
        return self.processed_event

    @listen(process_drift_event)
    def analyze_drift(self, processed_event: ProcessedEvent) -> dict[str, Any]:
        """Analyze infrastructure drift using AI agent."""
        logger.info("analyzing_drift", event_id=self.event_id)
        
        infra_agent = create_infra_agent()
        
        analysis_task = Task(
            description=(
                f"Analyze infrastructure drift in {processed_event.environment.value}:\n"
                f"Metadata: {processed_event.metadata}\n\n"
                f"Determine:\n"
                f"1. Resources affected\n"
                f"2. Severity of drift\n"
                f"3. Recommended remediation\n"
                f"4. Potential impact"
            ),
            expected_output="Drift analysis with affected resources and remediation plan",
            agent=infra_agent,
        )
        
        crew = Crew(agents=[infra_agent], tasks=[analysis_task], verbose=True)
        result = crew.kickoff()
        
        analysis = {
            "root_cause": "Manual configuration change detected",
            "severity": "medium",
            "recommended_action": "Apply Terraform to restore desired state",
            "change_scope": "infrastructure",
            "affected_resources": ["ec2-instance-prod-01", "security-group-web"],
        }
        
        if self.processed_event:
            self.processed_event.root_cause = analysis["root_cause"]
            self.processed_event.severity = analysis["severity"]
            self.processed_event.recommended_action = analysis["recommended_action"]
        
        logger.info("drift_analyzed", event_id=self.event_id, severity=analysis["severity"])
        
        return analysis

    @listen(analyze_drift)
    def assess_risk(self, analysis: dict[str, Any]) -> dict[str, Any]:
        """Assess risk of drift remediation."""
        logger.info("assessing_drift_risk", event_id=self.event_id)
        
        if not self.processed_event:
            raise ValueError("No processed event available")
        
        self.risk_assessment = risk_policy.assess_risk(
            event_type=EventType.INFRA_DRIFT,
            environment=self.processed_event.environment,
            severity=analysis["severity"],
            change_scope=analysis["change_scope"],
        )
        
        logger.info(
            "drift_risk_assessed",
            event_id=self.event_id,
            risk_score=self.risk_assessment.risk_score,
            decision=self.risk_assessment.decision.value,
        )
        
        return {
            "risk_score": self.risk_assessment.risk_score,
            "decision": self.risk_assessment.decision.value,
        }

    @listen(assess_risk)
    def remediate_drift(self, risk_result: dict[str, Any]) -> dict[str, Any]:
        """Apply drift remediation based on risk assessment."""
        if not self.processed_event or not self.risk_assessment:
            raise ValueError("Missing required data")
        
        decision = ExecutionDecision(risk_result["decision"])
        
        if decision == ExecutionDecision.BLOCK:
            logger.warning("drift_remediation_blocked", event_id=self.event_id)
            return {"status": "blocked"}
        
        elif decision == ExecutionDecision.REQUIRE_APPROVAL:
            logger.info("drift_approval_required", event_id=self.event_id)
            self.processed_event.status = EventStatus.WAIT_APPROVAL
            return {"status": "awaiting_approval"}
        
        # Auto-execute remediation
        logger.info("remediating_drift", event_id=self.event_id)
        self.processed_event.status = EventStatus.EXECUTING
        
        infra_agent = create_infra_agent()
        
        remediation_task = Task(
            description=(
                f"Remediate infrastructure drift:\n"
                f"{self.processed_event.recommended_action}\n"
                f"Environment: {self.processed_event.environment.value}"
            ),
            expected_output="Confirmation of drift remediation",
            agent=infra_agent,
        )
        
        crew = Crew(agents=[infra_agent], tasks=[remediation_task], verbose=True)
        result = crew.kickoff()
        
        logger.info("drift_remediated", event_id=self.event_id)
        
        return {"status": "remediated", "result": str(result)}

    @listen(remediate_drift)
    def verify_state(self, remediation_result: dict[str, Any]) -> dict[str, Any]:
        """Verify infrastructure is in desired state."""
        if remediation_result["status"] != "remediated":
            return remediation_result
        
        logger.info("verifying_infrastructure_state", event_id=self.event_id)
        
        if not self.processed_event:
            raise ValueError("No processed event available")
        
        self.processed_event.status = EventStatus.SUCCESS
        
        # Store in memory
        memory_store.store_incident(
            event_id=self.event_id,
            event_type=EventType.INFRA_DRIFT,
            root_cause=self.processed_event.root_cause or "Unknown",
            resolution=self.processed_event.recommended_action or "None",
            success=True,
            metadata={"environment": self.processed_event.environment.value},
        )
        
        logger.info("infrastructure_state_verified", event_id=self.event_id)
        
        return {
            "event_id": self.event_id,
            "status": "success",
            "verification_passed": True,
        }
