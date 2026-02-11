"""Unit tests for risk policy engine."""

import pytest

from opsorchestrion.core.risk_policy import (
    RiskPolicyEngine,
    RiskLevel,
    ExecutionDecision,
)
from opsorchestrion.models.events import EventType, Environment


class TestRiskPolicyEngine:
    """Test risk policy engine."""

    def setup_method(self):
        """Set up test fixtures."""
        self.engine = RiskPolicyEngine()

    def test_low_risk_auto_execute(self):
        """Test low risk scenario results in auto-execute."""
        assessment = self.engine.assess_risk(
            event_type=EventType.CI_FAILURE,
            environment=Environment.DEVELOPMENT,
            severity="low",
            change_scope="dependency",
        )
        
        assert assessment.risk_level == RiskLevel.LOW
        assert assessment.decision == ExecutionDecision.AUTO_EXECUTE
        assert assessment.risk_score < 30

    def test_high_risk_requires_approval(self):
        """Test high risk scenario requires approval."""
        assessment = self.engine.assess_risk(
            event_type=EventType.INFRA_DRIFT,
            environment=Environment.PRODUCTION,
            severity="high",
            change_scope="infrastructure",
        )
        
        assert assessment.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]
        assert assessment.decision in [
            ExecutionDecision.REQUIRE_APPROVAL,
            ExecutionDecision.BLOCK,
        ]
        assert assessment.risk_score >= 60

    def test_production_increases_risk(self):
        """Test production environment increases risk score."""
        dev_assessment = self.engine.assess_risk(
            event_type=EventType.CI_FAILURE,
            environment=Environment.DEVELOPMENT,
            severity="medium",
            change_scope="code",
        )
        
        prod_assessment = self.engine.assess_risk(
            event_type=EventType.CI_FAILURE,
            environment=Environment.PRODUCTION,
            severity="medium",
            change_scope="code",
        )
        
        assert prod_assessment.risk_score > dev_assessment.risk_score

    def test_infrastructure_scope_increases_risk(self):
        """Test infrastructure changes have higher risk than dependencies."""
        dependency_assessment = self.engine.assess_risk(
            event_type=EventType.CI_FAILURE,
            environment=Environment.STAGING,
            severity="low",
            change_scope="dependency",
        )
        
        infra_assessment = self.engine.assess_risk(
            event_type=EventType.CI_FAILURE,
            environment=Environment.STAGING,
            severity="low",
            change_scope="infrastructure",
        )
        
        assert infra_assessment.risk_score > dependency_assessment.risk_score

    def test_risk_factors_included(self):
        """Test risk assessment includes all factors."""
        assessment = self.engine.assess_risk(
            event_type=EventType.CI_FAILURE,
            environment=Environment.STAGING,
            severity="medium",
            change_scope="code",
        )
        
        assert "environment_risk" in assessment.factors
        assert "scope_risk" in assessment.factors
        assert "severity_risk" in assessment.factors
        assert "event_type_risk" in assessment.factors

    def test_reasoning_generated(self):
        """Test reasoning is generated for decisions."""
        assessment = self.engine.assess_risk(
            event_type=EventType.CI_FAILURE,
            environment=Environment.PRODUCTION,
            severity="critical",
            change_scope="infrastructure",
        )
        
        assert assessment.reasoning
        assert "Risk score" in assessment.reasoning
        assert "production" in assessment.reasoning.lower()
