"""Risk policy engine for determining execution strategy."""

from enum import Enum
from typing import Any
from pydantic import BaseModel

from opsorchestrion.core.config import settings
from opsorchestrion.models.events import Environment, EventType


class RiskLevel(str, Enum):
    """Risk level classification."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ExecutionDecision(str, Enum):
    """Execution decision based on risk assessment."""

    AUTO_EXECUTE = "auto_execute"
    REQUIRE_APPROVAL = "require_approval"
    BLOCK = "block"


class RiskAssessment(BaseModel):
    """Risk assessment result."""

    risk_score: int  # 0-100
    risk_level: RiskLevel
    decision: ExecutionDecision
    factors: dict[str, Any]
    reasoning: str


class RiskPolicyEngine:
    """
    Evaluates risk and determines execution strategy.
    
    Risk scoring is based on:
    - Environment (production = higher risk)
    - Change scope (infrastructure > code > dependencies)
    - Error severity
    - Historical success rate
    """

    def __init__(self) -> None:
        """Initialize risk policy engine."""
        self.auto_execute_threshold = settings.risk_auto_execute_threshold
        self.approval_threshold = settings.risk_require_approval_threshold
        self.block_threshold = settings.risk_block_threshold

    def assess_risk(
        self,
        event_type: EventType,
        environment: Environment,
        severity: str,
        change_scope: str,
        metadata: dict[str, Any] | None = None,
    ) -> RiskAssessment:
        """
        Assess risk and determine execution decision.
        
        Args:
            event_type: Type of event
            environment: Target environment
            severity: Error severity (low, medium, high, critical)
            change_scope: Scope of changes (dependency, code, config, infrastructure)
            metadata: Additional context
            
        Returns:
            RiskAssessment with score, level, and decision
        """
        metadata = metadata or {}
        factors: dict[str, Any] = {}
        
        # Base score
        risk_score = 0
        
        # Environment risk (0-40 points)
        env_risk = self._calculate_environment_risk(environment)
        risk_score += env_risk
        factors["environment_risk"] = env_risk
        
        # Change scope risk (0-30 points)
        scope_risk = self._calculate_scope_risk(change_scope)
        risk_score += scope_risk
        factors["scope_risk"] = scope_risk
        
        # Severity risk (0-20 points)
        severity_risk = self._calculate_severity_risk(severity)
        risk_score += severity_risk
        factors["severity_risk"] = severity_risk
        
        # Event type risk (0-10 points)
        type_risk = self._calculate_event_type_risk(event_type)
        risk_score += type_risk
        factors["event_type_risk"] = type_risk
        
        # Determine risk level
        risk_level = self._determine_risk_level(risk_score)
        
        # Make execution decision
        decision = self._make_decision(risk_score)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            risk_score, environment, severity, change_scope, decision
        )
        
        return RiskAssessment(
            risk_score=risk_score,
            risk_level=risk_level,
            decision=decision,
            factors=factors,
            reasoning=reasoning,
        )

    def _calculate_environment_risk(self, environment: Environment) -> int:
        """Calculate risk based on environment."""
        env_scores = {
            Environment.DEVELOPMENT: 5,
            Environment.QA: 10,
            Environment.STAGING: 15,
            Environment.PRODUCTION: 40,
        }
        return env_scores.get(environment, 20)

    def _calculate_scope_risk(self, scope: str) -> int:
        """Calculate risk based on change scope."""
        scope_scores = {
            "dependency": 5,
            "config": 10,
            "code": 15,
            "database": 25,
            "infrastructure": 30,
        }
        return scope_scores.get(scope.lower(), 15)

    def _calculate_severity_risk(self, severity: str) -> int:
        """Calculate risk based on severity."""
        severity_scores = {
            "low": 5,
            "medium": 10,
            "high": 15,
            "critical": 20,
        }
        return severity_scores.get(severity.lower(), 10)

    def _calculate_event_type_risk(self, event_type: EventType) -> int:
        """Calculate risk based on event type."""
        type_scores = {
            EventType.CI_FAILURE: 5,
            EventType.DEPLOYMENT_FAILED: 8,
            EventType.INFRA_DRIFT: 10,
            EventType.SECURITY_ALERT: 10,
            EventType.RESOURCE_THRESHOLD: 7,
        }
        return type_scores.get(event_type, 5)

    def _determine_risk_level(self, risk_score: int) -> RiskLevel:
        """Determine risk level from score."""
        if risk_score < 30:
            return RiskLevel.LOW
        elif risk_score < 60:
            return RiskLevel.MEDIUM
        elif risk_score < 80:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL

    def _make_decision(self, risk_score: int) -> ExecutionDecision:
        """Make execution decision based on risk score."""
        if risk_score >= self.block_threshold:
            return ExecutionDecision.BLOCK
        elif risk_score >= self.approval_threshold:
            return ExecutionDecision.REQUIRE_APPROVAL
        else:
            return ExecutionDecision.AUTO_EXECUTE

    def _generate_reasoning(
        self,
        risk_score: int,
        environment: Environment,
        severity: str,
        change_scope: str,
        decision: ExecutionDecision,
    ) -> str:
        """Generate human-readable reasoning for the decision."""
        reasoning_parts = [
            f"Risk score: {risk_score}/100",
            f"Environment: {environment.value}",
            f"Severity: {severity}",
            f"Change scope: {change_scope}",
        ]
        
        if decision == ExecutionDecision.AUTO_EXECUTE:
            reasoning_parts.append(
                "Low risk - safe for automatic execution with verification"
            )
        elif decision == ExecutionDecision.REQUIRE_APPROVAL:
            reasoning_parts.append(
                "Medium/High risk - requires human approval before execution"
            )
        else:
            reasoning_parts.append(
                "Critical risk - execution blocked, manual intervention required"
            )
        
        return " | ".join(reasoning_parts)


# Global instance
risk_policy = RiskPolicyEngine()
