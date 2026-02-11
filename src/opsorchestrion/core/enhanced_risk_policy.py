"""Enhanced risk policy with historical confidence scoring."""

from typing import Any

from opsorchestrion.core.risk_policy import RiskPolicyEngine, RiskAssessment
from opsorchestrion.core.memory import memory_store
from opsorchestrion.core.logger import get_logger
from opsorchestrion.models.events import EventType, Environment

logger = get_logger(__name__)


class EnhancedRiskPolicy(RiskPolicyEngine):
    """
    Enhanced risk policy with historical confidence weighting.
    
    Extends base risk policy to include:
    - Historical success rate analysis
    - Confidence scoring based on past incidents
    - Dynamic threshold adjustment
    """

    def assess_risk_with_history(
        self,
        event_type: EventType,
        environment: Environment,
        severity: str,
        change_scope: str,
        metadata: dict[str, Any] | None = None,
    ) -> RiskAssessment:
        """
        Assess risk with historical confidence weighting.
        
        Args:
            event_type: Type of event
            environment: Target environment
            severity: Error severity
            change_scope: Scope of changes
            metadata: Additional context
            
        Returns:
            Enhanced RiskAssessment with confidence score
        """
        # Get base risk assessment
        base_assessment = self.assess_risk(
            event_type=event_type,
            environment=environment,
            severity=severity,
            change_scope=change_scope,
            metadata=metadata,
        )
        
        # Calculate historical confidence
        confidence_adjustment = self._calculate_confidence_adjustment(
            event_type=event_type,
            environment=environment,
        )
        
        # Adjust risk score based on confidence
        adjusted_score = base_assessment.risk_score + confidence_adjustment
        adjusted_score = max(0, min(100, adjusted_score))  # Clamp to 0-100
        
        # Determine new risk level and decision
        risk_level = self._determine_risk_level(adjusted_score)
        decision = self._make_decision(adjusted_score)
        
        # Enhanced reasoning
        reasoning_parts = [
            base_assessment.reasoning,
            f"Historical confidence adjustment: {confidence_adjustment:+d}",
            f"Adjusted risk score: {adjusted_score}/100",
        ]
        
        logger.info(
            "enhanced_risk_assessed",
            event_type=event_type.value,
            base_score=base_assessment.risk_score,
            confidence_adjustment=confidence_adjustment,
            adjusted_score=adjusted_score,
        )
        
        return RiskAssessment(
            risk_score=adjusted_score,
            risk_level=risk_level,
            decision=decision,
            factors={
                **base_assessment.factors,
                "confidence_adjustment": confidence_adjustment,
                "historical_success_rate": self._get_success_rate(event_type),
            },
            reasoning=" | ".join(reasoning_parts),
        )

    def _calculate_confidence_adjustment(
        self,
        event_type: EventType,
        environment: Environment,
    ) -> int:
        """
        Calculate risk adjustment based on historical confidence.
        
        Higher success rate = lower risk (negative adjustment)
        Lower success rate = higher risk (positive adjustment)
        
        Args:
            event_type: Type of event
            environment: Target environment
            
        Returns:
            Risk score adjustment (-20 to +20)
        """
        # Get historical success rate
        success_rate = self._get_success_rate(event_type)
        
        if success_rate == 0:
            # No history - slight increase in caution
            return 5
        
        # Convert success rate to confidence adjustment
        # 100% success = -20 (reduce risk)
        # 50% success = 0 (no change)
        # 0% success = +20 (increase risk)
        adjustment = int((50 - success_rate) * 0.4)
        
        logger.info(
            "confidence_calculated",
            event_type=event_type.value,
            success_rate=success_rate,
            adjustment=adjustment,
        )
        
        return adjustment

    def _get_success_rate(self, event_type: EventType) -> float:
        """
        Get historical success rate for event type.
        
        Args:
            event_type: Type of event
            
        Returns:
            Success rate percentage (0-100)
        """
        return memory_store.get_success_rate(event_type, days=30)


# Global enhanced policy instance
enhanced_risk_policy = EnhancedRiskPolicy()
