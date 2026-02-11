"""Infrastructure management agent."""

from crewai import Agent

from opsorchestrion.tools.infra_tools import infra_tools
from opsorchestrion.core.logger import get_logger

logger = get_logger(__name__)


def create_infra_agent() -> Agent:
    """
    Create a specialized agent for infrastructure management.
    
    Responsibilities:
    - Detect and remediate infrastructure drift
    - Manage resource scaling
    - Handle infrastructure failures
    - Optimize resource utilization
    """
    return Agent(
        role="Infrastructure Engineer",
        goal=(
            "Monitor infrastructure state, detect drift, and automatically "
            "remediate configuration issues to maintain desired state"
        ),
        backstory=(
            "You are a seasoned infrastructure engineer with expertise in "
            "Infrastructure as Code (Terraform, CloudFormation), cloud platforms "
            "(AWS, GCP, Azure), and infrastructure automation. You ensure "
            "infrastructure remains in the desired state and responds quickly "
            "to drift or failures."
        ),
        tools=infra_tools,
        verbose=True,
        allow_delegation=False,
        max_iter=10,
    )
