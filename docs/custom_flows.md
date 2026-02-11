# Creating Custom Flows

## Table of Contents
- [Flow Overview](#flow-overview)
- [Creating a New Flow](#creating-a-new-flow)
- [Flow Best Practices](#flow-best-practices)
- [Testing Flows](#testing-flows)

---

## Flow Overview

CrewAI Flows orchestrate multi-agent workflows in OpsOrchestrion. Each flow handles a specific event type and coordinates agents, tools, and decision logic.

---

## Creating a New Flow

### Step 1: Define Flow Class

```python
# flows/security_alert_flow.py

from crewai.flow.flow import Flow, listen, start
from opsorchestrion.models.events import IncomingEvent
from opsorchestrion.agents import SecurityAgent
from opsorchestrion.core.risk_policy import RiskPolicyEngine

class SecurityAlertFlow(Flow):
    """Handle security vulnerability alerts."""
    
    @start()
    def receive_event(self, event: IncomingEvent):
        """Initialize flow with event."""
        self.event = event
        return event
    
    @listen(receive_event)
    def analyze_vulnerability(self):
        """Analyze security vulnerability."""
        agent = SecurityAgent().create_agent()
        result = agent.analyze(self.event)
        return result
    
    @listen(analyze_vulnerability)
    def assess_risk(self, analysis):
        """Calculate risk score."""
        risk_engine = RiskPolicyEngine()
        risk_score = risk_engine.calculate_risk(self.event, analysis)
        return risk_score
    
    @listen(assess_risk)
    def execute_remediation(self, risk_score):
        """Execute remediation if approved."""
        if risk_score < 30:
            # Auto-execute
            return self.patch_vulnerability()
        else:
            # Request approval
            return self.request_approval(risk_score)
```

### Step 2: Register Flow

```python
# api/router.py

from opsorchestrion.flows.security_alert_flow import SecurityAlertFlow

class EventRouter:
    def __init__(self):
        self._flow_registry = {
            EventType.SECURITY_ALERT: SecurityAlertFlow,
            # ... other flows
        }
```

---

## Flow Best Practices

1. **Keep flows focused** - One flow per event type
2. **Use structured state** - Store flow state in Pydantic models
3. **Handle errors gracefully** - Add try/except blocks
4. **Log extensively** - Log all state transitions
5. **Make flows idempotent** - Safe to retry

---

## Testing Flows

```python
# tests/test_security_alert_flow.py

def test_security_alert_flow():
    event = IncomingEvent(
        event_type="security_alert",
        source="snyk",
        environment="production"
    )
    
    flow = SecurityAlertFlow()
    result = flow.kickoff(event)
    
    assert result.success == True
```

---

**Next Steps:**
- [Tool Development](tools.md)
- [Multi-Agent System](agents.md)
