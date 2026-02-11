# Multi-Agent System Documentation

## Table of Contents
- [Agent Overview](#agent-overview)
- [Agent Architecture](#agent-architecture)
- [Specialized Agents](#specialized-agents)
- [Agent Communication](#agent-communication)
- [Creating Custom Agents](#creating-custom-agents)

---

## Agent Overview

OpsOrchestrion uses a **multi-agent system** powered by CrewAI, where specialized AI agents collaborate to analyze incidents and plan remediation actions. Each agent has domain expertise and access to specific tools.

### Why Multi-Agent?

**Traditional Approach:**
- Single monolithic AI tries to handle everything
- Generic responses, lacks domain expertise
- Difficult to maintain and extend

**Multi-Agent Approach:**
- Specialized agents with focused expertise
- Parallel processing for faster resolution
- Modular and extensible architecture
- Better reasoning through collaboration

---

## Agent Architecture

### Base Agent Structure

```python
from crewai import Agent
from opsorchestrion.core.logger import get_logger

class BaseAgent:
    """Base class for all OpsOrchestrion agents."""
    
    def __init__(self, tools: list):
        self.tools = tools
        self.logger = get_logger(__name__)
    
    @property
    def role(self) -> str:
        """Agent's role/title."""
        raise NotImplementedError
    
    @property
    def goal(self) -> str:
        """Agent's primary objective."""
        raise NotImplementedError
    
    @property
    def backstory(self) -> str:
        """Agent's background and expertise."""
        raise NotImplementedError
    
    def create_agent(self) -> Agent:
        """Create and return CrewAI agent instance."""
        return Agent(
            role=self.role,
            goal=self.goal,
            backstory=self.backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False
        )
```

### Agent Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialized
    Initialized --> Analyzing: Receive task
    Analyzing --> Planning: Analysis complete
    Planning --> Executing: Plan approved
    Executing --> Verifying: Execution complete
    Verifying --> Success: Verification passed
    Verifying --> Failed: Verification failed
    Success --> [*]
    Failed --> [*]
```

---

## Specialized Agents

### 1. CI/CD Agent

**Role:** Build and Deployment Reliability Engineer

**Expertise:**
- CI/CD pipeline analysis
- Build failure diagnosis
- Dependency management
- Test failure investigation
- Deployment automation

**Tools:**
- `GitTool` - Repository operations
- `DockerTool` - Container builds
- `ShellTool` - Command execution

**Example Analysis:**

```python
# Input: CI failure event
{
    "event_type": "ci_failure",
    "logs": "ModuleNotFoundError: No module named 'requests'",
    "repo": "backend-service"
}

# Agent reasoning:
"""
Analyzing build logs...
Error pattern detected: Missing Python dependency
Root cause: 'requests' package not in requirements.txt
Recommended action: Add 'requests==2.31.0' to requirements.txt
Risk assessment: Low (staging environment, common fix)
"""

# Output:
{
    "root_cause": "Missing Python dependency: requests",
    "recommended_action": "Add requests==2.31.0 to requirements.txt and trigger rebuild",
    "confidence": 0.95
}
```

**Common Scenarios:**
- Missing dependencies
- Syntax errors in code
- Test failures
- Docker build failures
- Deployment configuration errors

---

### 2. Infrastructure Agent

**Role:** Infrastructure Reliability Engineer

**Expertise:**
- Infrastructure drift detection
- Terraform state analysis
- Cloud resource management
- Configuration management
- Capacity planning

**Tools:**
- `TerraformTool` - Infrastructure as code
- `CloudTool` - Cloud provider APIs
- `GitTool` - Version control

**Example Analysis:**

```python
# Input: Infrastructure drift event
{
    "event_type": "infra_drift",
    "source": "terraform",
    "drift_details": "Security group rules modified outside Terraform"
}

# Agent reasoning:
"""
Analyzing Terraform state...
Drift detected in security group sg-abc123
Manual changes detected: Port 22 opened to 0.0.0.0/0
Recommended action: Restore Terraform-managed state
Risk assessment: High (production, security impact)
"""

# Output:
{
    "root_cause": "Manual security group modification outside Terraform",
    "recommended_action": "Run terraform apply to restore managed state",
    "confidence": 0.90,
    "requires_approval": true
}
```

**Common Scenarios:**
- Configuration drift
- Resource scaling issues
- Security group changes
- Network configuration errors
- Cost optimization opportunities

---

### 3. Kubernetes Agent

**Role:** Container Orchestration Specialist

**Expertise:**
- Pod failure diagnosis
- Resource constraint analysis
- Deployment troubleshooting
- Service mesh issues
- Cluster health monitoring

**Tools:**
- `KubernetesTool` - kubectl operations
- `DockerTool` - Container inspection
- `LogTool` - Log aggregation

**Example Analysis:**

```python
# Input: Pod crash event
{
    "event_type": "deployment_failed",
    "source": "kubernetes",
    "logs": "OOMKilled: Container exceeded memory limit"
}

# Agent reasoning:
"""
Analyzing pod logs and events...
Container killed due to OOM (Out of Memory)
Current memory limit: 512Mi
Actual memory usage: 650Mi (peak)
Recommended action: Increase memory limit to 1Gi
Risk assessment: Medium (production, but safe change)
"""

# Output:
{
    "root_cause": "Container memory limit too low (512Mi < 650Mi actual)",
    "recommended_action": "Update deployment memory limit from 512Mi to 1Gi",
    "confidence": 0.92,
    "requires_approval": true
}
```

**Common Scenarios:**
- OOMKilled containers
- CrashLoopBackOff
- ImagePullBackOff
- Resource quota exceeded
- Liveness/readiness probe failures

---

## Agent Communication

### Task Assignment

Agents receive tasks from the CrewAI Flow engine:

```python
from crewai import Task

task = Task(
    description="""
    Analyze the following CI failure and determine root cause:
    
    Repository: backend-service
    Environment: staging
    Error: ModuleNotFoundError: No module named 'requests'
    
    Provide:
    1. Root cause analysis
    2. Recommended remediation action
    3. Risk assessment
    """,
    agent=ci_cd_agent,
    expected_output="Detailed analysis with root cause and action plan"
)
```

### Agent Collaboration

Agents can collaborate on complex incidents:

```python
# Sequential collaboration
ci_agent_task = Task(...)
infra_agent_task = Task(..., context=[ci_agent_task])  # Uses CI agent output

# Parallel collaboration
tasks = [
    Task(..., agent=ci_agent),
    Task(..., agent=infra_agent),
    Task(..., agent=k8s_agent)
]
crew.kickoff_async(tasks)  # Run in parallel
```

### Output Format

All agents return structured output:

```python
class AgentOutput(BaseModel):
    root_cause: str
    recommended_action: str
    confidence: float  # 0.0 - 1.0
    estimated_impact: str
    requires_approval: bool
    alternative_actions: List[str] = []
    metadata: Dict[str, Any] = {}
```

---

## Creating Custom Agents

### Step 1: Define Agent Class

```python
from opsorchestrion.agents.base import BaseAgent
from crewai import Agent

class DatabaseAgent(BaseAgent):
    """Agent for database operations and troubleshooting."""
    
    @property
    def role(self) -> str:
        return "Database Reliability Engineer"
    
    @property
    def goal(self) -> str:
        return "Maintain database health, performance, and availability"
    
    @property
    def backstory(self) -> str:
        return """
        You are an expert database administrator with 10+ years of experience
        in PostgreSQL, MySQL, and MongoDB. You specialize in:
        - Query optimization
        - Replication troubleshooting
        - Backup and recovery
        - Performance tuning
        - Connection pool management
        """
```

### Step 2: Create Custom Tools

```python
from crewai_tools import tool

@tool("database_query_analyzer")
def analyze_slow_query(query: str, execution_time: float) -> str:
    """
    Analyze a slow database query and suggest optimizations.
    
    Args:
        query: SQL query string
        execution_time: Query execution time in seconds
    
    Returns:
        Analysis and optimization suggestions
    """
    # Implementation
    return "Add index on user_id column to improve performance"

@tool("database_health_check")
def check_database_health(connection_string: str) -> dict:
    """
    Check database health metrics.
    
    Args:
        connection_string: Database connection string
    
    Returns:
        Health metrics dictionary
    """
    # Implementation
    return {
        "status": "healthy",
        "connections": 45,
        "replication_lag": 0.5
    }
```

### Step 3: Register Agent

```python
# In agents/__init__.py
from .database_agent import DatabaseAgent

# In flows/database_incident_flow.py
from opsorchestrion.agents import DatabaseAgent
from opsorchestrion.tools.database import analyze_slow_query, check_database_health

class DatabaseIncidentFlow(Flow):
    @start()
    def analyze_incident(self, event: IncomingEvent):
        tools = [analyze_slow_query, check_database_health]
        agent = DatabaseAgent(tools=tools).create_agent()
        
        task = Task(
            description=f"Analyze database incident: {event.error_message}",
            agent=agent,
            expected_output="Root cause and remediation plan"
        )
        
        result = agent.execute_task(task)
        return result
```

### Step 4: Register Event Type

```python
# In models/events.py
class EventType(str, Enum):
    CI_FAILURE = "ci_failure"
    INFRA_DRIFT = "infra_drift"
    DATABASE_ALERT = "database_alert"  # New event type

# In api/router.py
from opsorchestrion.flows.database_incident_flow import DatabaseIncidentFlow

class EventRouter:
    def __init__(self):
        self._flow_registry = {
            EventType.CI_FAILURE: CIFailureFlow,
            EventType.INFRA_DRIFT: InfraDriftFlow,
            EventType.DATABASE_ALERT: DatabaseIncidentFlow,  # Register flow
        }
```

---

## Agent Best Practices

### 1. Clear Role Definition
```python
# ❌ Bad: Vague role
role = "DevOps Engineer"

# ✅ Good: Specific role
role = "CI/CD Pipeline Reliability Engineer specializing in Jenkins and GitHub Actions"
```

### 2. Focused Goals
```python
# ❌ Bad: Too broad
goal = "Fix all infrastructure problems"

# ✅ Good: Specific goal
goal = "Diagnose and resolve CI/CD pipeline failures within 5 minutes"
```

### 3. Detailed Backstory
```python
# ❌ Bad: Generic backstory
backstory = "You are an expert in DevOps"

# ✅ Good: Detailed backstory
backstory = """
You are a senior DevOps engineer with 8 years of experience in:
- Jenkins pipeline development and troubleshooting
- Docker containerization and multi-stage builds
- Python dependency management (pip, poetry, conda)
- Git workflow automation and branch strategies
You have successfully resolved 500+ CI/CD incidents with 95% first-time fix rate.
"""
```

### 4. Tool Selection
```python
# ❌ Bad: Give all tools to all agents
tools = [git_tool, docker_tool, terraform_tool, k8s_tool, shell_tool]

# ✅ Good: Give only relevant tools
ci_agent_tools = [git_tool, docker_tool, shell_tool]
infra_agent_tools = [terraform_tool, cloud_tool, git_tool]
k8s_agent_tools = [k8s_tool, docker_tool, log_tool]
```

### 5. Structured Output
```python
# ❌ Bad: Unstructured text output
return "The problem is a missing dependency. You should add it to requirements.txt"

# ✅ Good: Structured output
return {
    "root_cause": "Missing Python dependency: requests",
    "recommended_action": "Add 'requests==2.31.0' to requirements.txt",
    "confidence": 0.95,
    "estimated_time": "2 minutes",
    "requires_approval": false
}
```

---

## Agent Performance Tuning

### LLM Configuration

```python
from langchain_openai import ChatOpenAI

# Fast but less accurate (development)
llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.3)

# Slower but more accurate (production)
llm = ChatOpenAI(model="gpt-4", temperature=0.7)

# Balanced (recommended)
llm = ChatOpenAI(model="gpt-4-turbo", temperature=0.5)
```

### Prompt Engineering

```python
# Include examples in backstory
backstory = """
...
Example incident resolutions:
1. Missing dependency → Add to requirements.txt
2. Syntax error → Fix code and commit
3. Test failure → Debug test, fix code or test
"""
```

### Caching

```python
# Cache agent responses for similar incidents
from functools import lru_cache

@lru_cache(maxsize=100)
def analyze_incident(incident_hash: str) -> dict:
    # Agent analysis
    pass
```

---

## Monitoring Agents

### Agent Metrics

```python
# Track agent performance
agent_execution_time = Histogram(
    'agent_execution_seconds',
    'Agent execution time',
    ['agent_name', 'task_type']
)

agent_success_rate = Gauge(
    'agent_success_rate',
    'Agent success rate',
    ['agent_name']
)
```

### Logging

```python
logger.info(
    "agent_task_started",
    agent=agent.role,
    task=task.description,
    event_id=event.event_id
)

logger.info(
    "agent_task_completed",
    agent=agent.role,
    duration=duration,
    confidence=result.confidence
)
```

---

**Next Steps:**
- [Risk Policy Engine](risk_policy.md)
- [Tool Development](tools.md)
- [Creating Custom Flows](custom_flows.md)
