"""Flow collection."""

from opsorchestrion.flows.ci_failure_flow import CIFailureFlow
from opsorchestrion.flows.infra_drift_flow import InfraDriftFlow

__all__ = ["CIFailureFlow", "InfraDriftFlow"]
