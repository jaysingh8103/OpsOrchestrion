"""Agent collection."""

from opsorchestrion.agents.ci_agent import create_ci_agent
from opsorchestrion.agents.infra_agent import create_infra_agent
from opsorchestrion.agents.k8s_agent import create_k8s_agent

__all__ = ["create_ci_agent", "create_infra_agent", "create_k8s_agent"]
