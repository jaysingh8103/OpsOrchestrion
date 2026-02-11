"""CI/CD failure analysis agent."""

from crewai import Agent

from opsorchestrion.tools.ci_tools import ci_tools
from opsorchestrion.core.logger import get_logger

logger = get_logger(__name__)


def create_ci_agent() -> Agent:
    """
    Create a specialized agent for CI/CD failure analysis and remediation.
    
    Responsibilities:
    - Analyze build and test failures
    - Identify root causes
    - Recommend and execute fixes
    - Verify resolutions
    """
    return Agent(
        role="CI/CD Specialist",
        goal=(
            "Analyze CI/CD failures, identify root causes, and implement "
            "automated fixes to restore build and deployment pipelines"
        ),
        backstory=(
            "You are an expert DevOps engineer specializing in CI/CD systems. "
            "You have deep knowledge of build systems, dependency management, "
            "testing frameworks, and deployment pipelines. You excel at quickly "
            "diagnosing build failures and implementing reliable fixes."
        ),
        tools=ci_tools,
        verbose=True,
        allow_delegation=False,
        max_iter=10,
    )
