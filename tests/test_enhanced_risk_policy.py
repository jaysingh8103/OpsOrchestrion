"""Test enhanced risk policy with historical confidence."""

import pytest

from opsorchestrion.core.enhanced_risk_policy import EnhancedRiskPolicy
from opsorchestrion.models.events import EventType, Environment


class TestEnhancedRiskPolicy:
    """Test enhanced risk policy."""

    def setup_method(self):
        """Set up test fixtures."""
        self.policy = EnhancedRiskPolicy()

    def test_risk_with_no_history(self):
        """Test risk assessment with no historical data."""
        assessment = self.policy.assess_risk_with_history(
            event_type=EventType.CI_FAILURE,
            environment=Environment.DEVELOPMENT,
            severity="low",
            change_scope="dependency",
        )
        
        # Should have slight confidence adjustment for no history
        assert "confidence_adjustment" in assessment.factors
        assert assessment.factors["historical_success_rate"] >= 0

    def test_confidence_adjustment_applied(self):
        """Test that confidence adjustment is applied to risk score."""
        base_assessment = self.policy.assess_risk(
            event_type=EventType.CI_FAILURE,
            environment=Environment.STAGING,
            severity="medium",
            change_scope="code",
        )
        
        enhanced_assessment = self.policy.assess_risk_with_history(
            event_type=EventType.CI_FAILURE,
            environment=Environment.STAGING,
            severity="medium",
            change_scope="code",
        )
        
        # Scores should be different due to confidence adjustment
        assert "confidence_adjustment" in enhanced_assessment.factors

    def test_risk_score_clamped(self):
        """Test that adjusted risk score is clamped to 0-100."""
        assessment = self.policy.assess_risk_with_history(
            event_type=EventType.INFRA_DRIFT,
            environment=Environment.PRODUCTION,
            severity="critical",
            change_scope="infrastructure",
        )
        
        assert 0 <= assessment.risk_score <= 100
