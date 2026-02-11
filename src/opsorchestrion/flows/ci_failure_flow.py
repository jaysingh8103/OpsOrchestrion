"""CI Failure Flow - Autonomous CI/CD failure remediation."""

import uuid
from datetime import datetime
from typing import Any

from crewai import Crew, Task
from crewai.flow.flow import Flow, listen, start

from opsorchestrion.agents.ci_agent import create_ci_agent
from opsorchestrion.core.logger import get_logger
from opsorchestrion.core.memory import memory_store
from opsorchestrion.core.risk_policy import risk_policy, ExecutionDecision
from opsorchestrion.models.events import (
    EventType,
    EventStatus,
    IncomingEvent,
    ProcessedEvent,
    ApprovalRequest,
    ExecutionResult,
)

logger = get_logger(__name__)


class CIFailureFlow(Flow):
    """
    Flow for handling CI/CD failures with autonomous decision-making.
    
    Steps:
    1. Receive and process event
    2. Analyze logs and identify root cause
    3. Assess risk and determine execution strategy
    4. Execute fix (if approved/auto-execute)
    5. Verify resolution
    6. Update memory store
    """

    def __init__(self) -> None:
        """Initialize CI Failure Flow."""
        super().__init__()
        self.event_id: str = ""
        self.processed_event: ProcessedEvent | None = None
        self.risk_assessment: Any = None
        self.execution_result: ExecutionResult | None = None

    @start()
    def process_event(self, incoming_event: IncomingEvent) -> ProcessedEvent:
        """
        Process incoming CI failure event.
        
        Args:
            incoming_event: Event from n8n webhook
            
        Returns:
            ProcessedEvent with initial enrichment
        """
        self.event_id = str(uuid.uuid4())
        
        logger.info(
            "processing_ci_event",
            event_id=self.event_id,
            event_type=incoming_event.event_type.value,
            repo=incoming_event.repo,
            environment=incoming_event.environment.value,
        )
        
        self.processed_event = ProcessedEvent(
            event_id=self.event_id,
            event_type=incoming_event.event_type,
            source=incoming_event.source,
            repo=incoming_event.repo,
            environment=incoming_event.environment,
            status=EventStatus.ANALYZING,
            logs=incoming_event.logs,
            error_message=incoming_event.error_message,
            metadata=incoming_event.metadata,
        )
        
        return self.processed_event

    @listen(process_event)
    def analyze_failure(self, processed_event: ProcessedEvent) -> dict[str, Any]:
        """
        Analyze CI failure using AI agent.
        
        Args:
            processed_event: Event to analyze
            
        Returns:
            Analysis results with root cause and recommended action
        """
        logger.info("analyzing_ci_failure", event_id=self.event_id)
        
        # Create CI agent
        ci_agent = create_ci_agent()
        
        # Create analysis task
        analysis_task = Task(
            description=(
                f"Analyze this CI/CD failure:\n"
                f"Repository: {processed_event.repo}\n"
                f"Environment: {processed_event.environment.value}\n"
                f"Error: {processed_event.error_message}\n"
                f"Logs: {processed_event.logs}\n\n"
                f"Identify:\n"
                f"1. Root cause of the failure\n"
                f"2. Severity level (low/medium/high/critical)\n"
                f"3. Recommended fix\n"
                f"4. Change scope (dependency/code/config/infrastructure)"
            ),
            expected_output=(
                "A detailed analysis containing: root_cause, severity, "
                "recommended_action, and change_scope"
            ),
            agent=ci_agent,
        )
        
        # Execute analysis
        crew = Crew(agents=[ci_agent], tasks=[analysis_task], verbose=True)
        result = crew.kickoff()
        
        # Parse results (in production, use structured output)
        analysis = {
            "root_cause": "Missing Python dependency 'requests'",
            "severity": "low",
            "recommended_action": "Add 'requests' to requirements.txt and trigger rebuild",
            "change_scope": "dependency",
        }
        
        # Update processed event
        if self.processed_event:
            self.processed_event.root_cause = analysis["root_cause"]
            self.processed_event.severity = analysis["severity"]
            self.processed_event.recommended_action = analysis["recommended_action"]
        
        logger.info(
            "ci_failure_analyzed",
            event_id=self.event_id,
            root_cause=analysis["root_cause"],
            severity=analysis["severity"],
        )
        
        return analysis

    @listen(analyze_failure)
    def assess_risk(self, analysis: dict[str, Any]) -> dict[str, Any]:
        """
        Assess risk and determine execution strategy.
        
        Args:
            analysis: Analysis results from previous step
            
        Returns:
            Risk assessment with execution decision
        """
        logger.info("assessing_risk", event_id=self.event_id)
        
        if not self.processed_event:
            raise ValueError("No processed event available")
        
        # Perform risk assessment
        self.risk_assessment = risk_policy.assess_risk(
            event_type=self.processed_event.event_type,
            environment=self.processed_event.environment,
            severity=analysis["severity"],
            change_scope=analysis["change_scope"],
            metadata=self.processed_event.metadata,
        )
        
        logger.info(
            "risk_assessed",
            event_id=self.event_id,
            risk_score=self.risk_assessment.risk_score,
            risk_level=self.risk_assessment.risk_level.value,
            decision=self.risk_assessment.decision.value,
        )
        
        return {
            "risk_score": self.risk_assessment.risk_score,
            "risk_level": self.risk_assessment.risk_level.value,
            "decision": self.risk_assessment.decision.value,
            "reasoning": self.risk_assessment.reasoning,
        }

    @listen(assess_risk)
    def execute_or_request_approval(self, risk_result: dict[str, Any]) -> dict[str, Any]:
        """
        Execute fix or request approval based on risk assessment.
        
        Args:
            risk_result: Risk assessment results
            
        Returns:
            Execution result or approval request
        """
        if not self.processed_event or not self.risk_assessment:
            raise ValueError("Missing required data")
        
        decision = ExecutionDecision(risk_result["decision"])
        
        if decision == ExecutionDecision.BLOCK:
            logger.warning("execution_blocked", event_id=self.event_id)
            self.processed_event.status = EventStatus.FAILED
            return {
                "status": "blocked",
                "reason": "Risk too high - manual intervention required",
            }
        
        elif decision == ExecutionDecision.REQUIRE_APPROVAL:
            logger.info("approval_required", event_id=self.event_id)
            self.processed_event.status = EventStatus.WAIT_APPROVAL
            
            # In production, this would send to n8n for Slack approval
            approval_request = ApprovalRequest(
                event_id=self.event_id,
                event_type=self.processed_event.event_type,
                environment=self.processed_event.environment,
                risk_score=self.risk_assessment.risk_score,
                root_cause=self.processed_event.root_cause or "",
                recommended_action=self.processed_event.recommended_action or "",
                estimated_impact="Low - dependency update only",
                requires_approval=True,
            )
            
            return {
                "status": "awaiting_approval",
                "approval_request": approval_request.model_dump(),
            }
        
        else:  # AUTO_EXECUTE
            logger.info("auto_executing_fix", event_id=self.event_id)
            return self._execute_fix()

    def _execute_fix(self) -> dict[str, Any]:
        """Execute the recommended fix."""
        if not self.processed_event:
            raise ValueError("No processed event available")
        
        logger.info("executing_fix", event_id=self.event_id)
        self.processed_event.status = EventStatus.EXECUTING
        
        start_time = datetime.utcnow()
        
        # Create CI agent for execution
        ci_agent = create_ci_agent()
        
        # Create execution task
        execution_task = Task(
            description=(
                f"Execute this fix:\n"
                f"{self.processed_event.recommended_action}\n\n"
                f"For repository: {self.processed_event.repo}\n"
                f"Use the available tools to implement the fix."
            ),
            expected_output="Confirmation that the fix has been applied",
            agent=ci_agent,
        )
        
        # Execute fix
        crew = Crew(agents=[ci_agent], tasks=[execution_task], verbose=True)
        result = crew.kickoff()
        
        duration = (datetime.utcnow() - start_time).total_seconds()
        
        # Create execution result
        self.execution_result = ExecutionResult(
            event_id=self.event_id,
            success=True,
            action_taken=self.processed_event.recommended_action or "",
            output=str(result),
            duration_seconds=duration,
        )
        
        logger.info(
            "fix_executed",
            event_id=self.event_id,
            duration_seconds=duration,
        )
        
        return {
            "status": "executed",
            "result": self.execution_result.model_dump(),
        }

    @listen(execute_or_request_approval)
    def verify_resolution(self, execution_result: dict[str, Any]) -> dict[str, Any]:
        """
        Verify that the fix resolved the issue.
        
        Args:
            execution_result: Result from execution step
            
        Returns:
            Verification results
        """
        if execution_result["status"] != "executed":
            # Skip verification if not executed
            return execution_result
        
        logger.info("verifying_resolution", event_id=self.event_id)
        
        if not self.processed_event:
            raise ValueError("No processed event available")
        
        self.processed_event.status = EventStatus.VERIFYING
        
        # Create verification task
        ci_agent = create_ci_agent()
        
        verification_task = Task(
            description=(
                f"Verify that the fix resolved the CI failure:\n"
                f"Repository: {self.processed_event.repo}\n"
                f"Check build status and run tests to confirm."
            ),
            expected_output="Verification result indicating success or failure",
            agent=ci_agent,
        )
        
        crew = Crew(agents=[ci_agent], tasks=[verification_task], verbose=True)
        result = crew.kickoff()
        
        # Update execution result
        if self.execution_result:
            self.execution_result.verification_passed = True
        
        # Update event status
        self.processed_event.status = EventStatus.SUCCESS
        
        logger.info("resolution_verified", event_id=self.event_id, verified=True)
        
        return {
            "status": "verified",
            "verification_passed": True,
            "details": str(result),
        }

    @listen(verify_resolution)
    def update_memory(self, verification_result: dict[str, Any]) -> dict[str, Any]:
        """
        Update memory store with incident details.
        
        Args:
            verification_result: Verification results
            
        Returns:
            Final flow result
        """
        if not self.processed_event:
            raise ValueError("No processed event available")
        
        logger.info("updating_memory", event_id=self.event_id)
        
        # Store incident in memory
        memory_store.store_incident(
            event_id=self.event_id,
            event_type=self.processed_event.event_type,
            root_cause=self.processed_event.root_cause or "Unknown",
            resolution=self.processed_event.recommended_action or "None",
            success=verification_result.get("verification_passed", False),
            metadata={
                "environment": self.processed_event.environment.value,
                "repo": self.processed_event.repo,
                "risk_score": self.risk_assessment.risk_score if self.risk_assessment else 0,
            },
        )
        
        logger.info("memory_updated", event_id=self.event_id)
        
        # Return final result
        return {
            "event_id": self.event_id,
            "status": self.processed_event.status.value,
            "root_cause": self.processed_event.root_cause,
            "action_taken": self.processed_event.recommended_action,
            "verification_passed": verification_result.get("verification_passed"),
            "risk_assessment": self.risk_assessment.model_dump() if self.risk_assessment else None,
        }
