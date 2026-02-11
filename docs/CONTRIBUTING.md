# 🤝 Contributing to OpsOrchestrion

Thank you for your interest in contributing to OpsOrchestrion! We welcome contributions from the community and are excited to work with you to make this platform even better.

## 🌟 How You Can Contribute

We welcome contributions in many forms:

- 🔧 **New Tools** - Add support for additional DevOps platforms (Ansible, Chef, Puppet, etc.)
- 🤖 **Custom Agents** - Develop specialized agents for specific domains (Database, Security, Networking)
- 📊 **Integrations** - Connect with monitoring, ticketing, and communication tools
- 📖 **Documentation** - Improve guides, tutorials, and examples
- 🧪 **Testing** - Expand test coverage and add E2E scenarios
- 🐛 **Bug Fixes** - Fix issues and improve stability
- ✨ **Features** - Implement new capabilities and enhancements

## 🚀 Getting Started

### 1. Fork and Clone

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/jaysingh8103/opsorchestrion.git
cd opsorchestrion

# Add upstream remote
git remote add upstream https://github.com/originalowner/opsorchestrion.git
```

### 2. Set Up Development Environment

```bash
# Install Poetry (if not already installed)
pip install poetry

# Install all dependencies including dev dependencies
poetry install --with dev

# Activate virtual environment
poetry shell
```

### 3. Create a Feature Branch

```bash
# Sync with upstream
git fetch upstream
git checkout main
git merge upstream/main

# Create a new feature branch
git checkout -b feature/your-feature-name
```

## 💻 Development Workflow

### Code Standards

We maintain high code quality standards. All contributions must:

1. **Follow PEP 8** - Python style guide
2. **Use Black** - Code formatting (line length: 100)
3. **Pass Ruff** - Linting checks
4. **Pass MyPy** - Type checking
5. **Include Tests** - Maintain >80% code coverage
6. **Update Docs** - Keep documentation in sync

### Running Quality Checks

```bash
# Format code with Black
poetry run black src/ tests/

# Check linting with Ruff
poetry run ruff check src/ tests/

# Type checking with MyPy
poetry run mypy src/

# Run all checks together
poetry run black src/ tests/ && poetry run ruff check src/ tests/ && poetry run mypy src/
```

### Running Tests

```bash
# Run all tests
poetry run pytest tests/ -v

# Run with coverage report
poetry run pytest tests/ -v --cov=opsorchestrion --cov-report=html --cov-report=term

# Run specific test file
poetry run pytest tests/test_risk_policy.py -v

# Run tests matching a pattern
poetry run pytest tests/ -k "test_ci" -v
```

**Coverage Requirements:**
- Overall coverage: **>80%**
- New code coverage: **>90%**
- Critical modules (risk_policy, memory, agents): **>95%**

### Code Structure

```
src/opsorchestrion/
├── agents/          # CrewAI agents (CI, Infrastructure, K8s)
├── api/             # FastAPI application and routes
├── core/            # Core functionality (config, logging, risk policy, memory)
├── flows/           # CrewAI flows (CI failure, infra drift)
├── models/          # Pydantic models for data validation
└── tools/           # DevOps tools (CI, Terraform, K8s, Git)
```

## 📝 Contribution Guidelines

### Creating a New Tool

Tools are deterministic, isolated functions that agents can use to interact with DevOps platforms.

**Example: Adding a New CI Tool**

```python
# src/opsorchestrion/tools/ci_tools.py

from crewai_tools import BaseTool
from typing import Any

class CircleCITool(BaseTool):
    """Tool for interacting with CircleCI."""
    
    name: str = "CircleCI Tool"
    description: str = "Interact with CircleCI API to trigger builds and get status"
    
    def _run(self, action: str, **kwargs: Any) -> str:
        """Execute CircleCI action.
        
        Args:
            action: Action to perform (trigger_build, get_status, etc.)
            **kwargs: Additional parameters for the action
            
        Returns:
            Result of the action as a string
        """
        if action == "trigger_build":
            return self._trigger_build(**kwargs)
        elif action == "get_status":
            return self._get_status(**kwargs)
        else:
            return f"Unknown action: {action}"
    
    def _trigger_build(self, project: str, branch: str = "main") -> str:
        """Trigger a CircleCI build."""
        # Implementation here
        pass
    
    def _get_status(self, build_id: str) -> str:
        """Get CircleCI build status."""
        # Implementation here
        pass
```

**Add Tests:**

```python
# tests/test_circleci_tool.py

import pytest
from opsorchestrion.tools.ci_tools import CircleCITool

def test_circleci_trigger_build():
    """Test triggering a CircleCI build."""
    tool = CircleCITool()
    result = tool._run(action="trigger_build", project="my-project", branch="main")
    assert "triggered" in result.lower()

def test_circleci_get_status():
    """Test getting CircleCI build status."""
    tool = CircleCITool()
    result = tool._run(action="get_status", build_id="12345")
    assert result is not None
```

### Creating a Custom Agent

Agents are specialized AI entities with specific roles and expertise.

**Example: Adding a Database Agent**

```python
# src/opsorchestrion/agents/database_agent.py

from crewai import Agent
from opsorchestrion.agents.base import BaseAgent
from opsorchestrion.tools.database_tools import PostgreSQLTool, MySQLTool

class DatabaseAgent(BaseAgent):
    """Agent specialized in database operations and troubleshooting."""
    
    def create_agent(self) -> Agent:
        """Create the database agent."""
        return Agent(
            role="Database Reliability Engineer",
            goal="Maintain database health, performance, and availability",
            backstory=(
                "You are an expert database administrator with deep knowledge of "
                "PostgreSQL, MySQL, and MongoDB. You excel at diagnosing performance "
                "issues, optimizing queries, and ensuring data integrity."
            ),
            tools=[
                PostgreSQLTool(),
                MySQLTool(),
            ],
            verbose=self.verbose,
            allow_delegation=False,
        )
```

### Creating a Custom Flow

Flows orchestrate multiple agents to solve complex problems.

**Example: Database Incident Flow**

```python
# src/opsorchestrion/flows/database_incident_flow.py

from crewai.flow.flow import Flow, listen, start
from opsorchestrion.agents.database_agent import DatabaseAgent
from opsorchestrion.models.events import DatabaseEvent

class DatabaseIncidentFlow(Flow):
    """Flow for handling database incidents."""
    
    @start()
    def receive_event(self):
        """Receive and validate database event."""
        event = DatabaseEvent(**self.state.get("event_data"))
        self.state["event"] = event
        return event
    
    @listen(receive_event)
    def analyze_incident(self):
        """Analyze the database incident."""
        agent = DatabaseAgent().create_agent()
        # Analysis logic here
        pass
    
    @listen(analyze_incident)
    def remediate(self):
        """Execute remediation actions."""
        # Remediation logic here
        pass
```

## 🧪 Testing Guidelines

### Test Structure

```python
# tests/test_feature.py

import pytest
from opsorchestrion.module import Feature

class TestFeature:
    """Tests for Feature class."""
    
    def test_basic_functionality(self):
        """Test basic feature functionality."""
        feature = Feature()
        result = feature.do_something()
        assert result == expected_value
    
    def test_error_handling(self):
        """Test error handling."""
        feature = Feature()
        with pytest.raises(ValueError):
            feature.do_something_invalid()
    
    @pytest.mark.asyncio
    async def test_async_functionality(self):
        """Test async functionality."""
        feature = Feature()
        result = await feature.do_async_something()
        assert result is not None
```

### Test Categories

- **Unit Tests** - Test individual functions and classes in isolation
- **Integration Tests** - Test component interactions
- **E2E Tests** - Test complete workflows from event to resolution

## 📖 Documentation Guidelines

### Code Documentation

```python
def process_event(event: Event, risk_threshold: int = 30) -> ProcessingResult:
    """Process an incoming event and determine remediation strategy.
    
    This function analyzes the event, assesses risk, and determines whether
    to auto-execute remediation or request human approval.
    
    Args:
        event: The event to process
        risk_threshold: Risk score threshold for auto-execution (default: 30)
        
    Returns:
        ProcessingResult containing the remediation plan and execution status
        
    Raises:
        ValueError: If event type is not supported
        RiskPolicyError: If risk assessment fails
        
    Example:
        >>> event = Event(event_type="ci_failure", severity="high")
        >>> result = process_event(event, risk_threshold=50)
        >>> print(result.status)
        'pending_approval'
    """
    pass
```

### Updating Documentation

When adding new features, update:

1. **README.md** - If it's a major feature
2. **QUICKSTART.md** - If it affects installation/setup
3. **docs/** - Create detailed guides for complex features
4. **API docs** - Update OpenAPI/FastAPI docstrings
5. **CHANGELOG.md** - Document all changes

## 🔄 Pull Request Process

### 1. Prepare Your Changes

```bash
# Ensure all tests pass
poetry run pytest tests/ -v --cov

# Format and lint
poetry run black src/ tests/
poetry run ruff check src/ tests/
poetry run mypy src/

# Commit your changes
git add .
git commit -m "feat: add CircleCI integration tool"
```

### 2. Push to Your Fork

```bash
git push origin feature/your-feature-name
```

### 3. Create Pull Request

Go to GitHub and create a pull request from your fork to the main repository.

**PR Title Format:**
- `feat: add new feature` - New feature
- `fix: resolve bug in X` - Bug fix
- `docs: update installation guide` - Documentation
- `test: add tests for Y` - Tests
- `refactor: improve Z performance` - Refactoring
- `chore: update dependencies` - Maintenance

**PR Description Template:**

```markdown
## Description
Brief description of what this PR does.

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] All tests passing locally
- [ ] Code coverage >80%

## Checklist
- [ ] Code follows project style guidelines (Black, Ruff, MyPy)
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Dependent changes merged

## Screenshots (if applicable)
Add screenshots for UI changes.

## Additional Notes
Any additional context or notes for reviewers.
```

### 4. Code Review

- Maintainers will review your PR
- Address feedback and push updates
- Once approved, your PR will be merged

## 🎯 Contribution Areas

### High Priority

- **Integration with popular tools** - Jenkins, GitLab CI, ArgoCD, Flux
- **Cloud provider support** - AWS, GCP, Azure specific tools
- **Security scanning** - Trivy, Snyk, SonarQube integration
- **Observability** - Datadog, New Relic, Splunk integration

### Medium Priority

- **Additional agents** - Security, Network, Database, Storage
- **Custom flows** - Deployment rollback, security incident response
- **UI Dashboard** - React/Vue dashboard for monitoring
- **CLI Tool** - Command-line interface for OpsOrchestrion

### Documentation Needs

- **Tutorial videos** - Walkthrough guides
- **Architecture diagrams** - Detailed component diagrams
- **Use case examples** - Real-world scenarios
- **Best practices** - Production deployment guides

## 🌐 Community

### Communication Channels

- **GitHub Discussions** - General questions and ideas
- **GitHub Issues** - Bug reports and feature requests
- **Slack** - Real-time chat and support
- **Monthly Office Hours** - Live Q&A with maintainers

### Code of Conduct

We are committed to providing a welcoming and inclusive environment. Please:

- Be respectful and considerate
- Welcome newcomers and help them get started
- Focus on constructive feedback
- Respect differing viewpoints and experiences

## 📜 License

By contributing to OpsOrchestrion, you agree that your contributions will be licensed under the MIT License.

## 🙏 Recognition

Contributors will be:

- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation for significant features

## ❓ Questions?

- **General questions** - GitHub Discussions
- **Bug reports** - GitHub Issues
- **Security issues** - Email security@opsorchestrion.io
- **Feature requests** - GitHub Issues with "enhancement" label

---

**Thank you for contributing to OpsOrchestrion!** Together, we're building the future of autonomous DevOps. 🚀
