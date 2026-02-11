"""Kubernetes operations agent."""

from crewai import Agent

from opsorchestrion.tools.k8s_tools import k8s_tools
from opsorchestrion.core.logger import get_logger

logger = get_logger(__name__)


def create_k8s_agent() -> Agent:
    """
    Create a specialized agent for Kubernetes operations.
    
    Responsibilities:
    - Manage pod lifecycle
    - Handle deployment issues
    - Scale resources based on demand
    - Troubleshoot container failures
    """
    return Agent(
        role="Kubernetes Operator",
        goal=(
            "Manage Kubernetes clusters, troubleshoot pod failures, "
            "and ensure application availability and performance"
        ),
        backstory=(
            "You are a Kubernetes expert with deep knowledge of container "
            "orchestration, pod lifecycle management, networking, and storage. "
            "You excel at diagnosing and resolving cluster issues quickly "
            "to maintain high availability."
        ),
        tools=k8s_tools,
        verbose=True,
        allow_delegation=False,
        max_iter=10,
    )
