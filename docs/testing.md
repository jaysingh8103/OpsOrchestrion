# Testing Guide

## Table of Contents
- [Testing Strategy](#testing-strategy)
- [Unit Tests](#unit-tests)
- [Integration Tests](#integration-tests)
- [End-to-End Tests](#end-to-end-tests)
- [Running Tests](#running-tests)

---

## Testing Strategy

### Test Pyramid

```
       /\
      /E2E\      <- Few, slow, high-value
     /------\
    /  INT   \   <- Some, medium speed
   /----------\
  /   UNIT     \ <- Many, fast, focused
 /--------------\
```

- **Unit Tests**: 70% - Test individual functions
- **Integration Tests**: 20% - Test component interactions
- **E2E Tests**: 10% - Test complete workflows

---

## Unit Tests

### Testing Agents

```python
# tests/unit/test_ci_agent.py

import pytest
from opsorchestrion.agents.ci_cd_agent import CICDAgent

def test_ci_agent_analyzes_missing_dependency():
    agent = CICDAgent()
    
    event = {
        "logs": "ModuleNotFoundError: No module named 'requests'"
    }
    
    result = agent.analyze(event)
    
    assert "requests" in result.root_cause
    assert "requirements.txt" in result.recommended_action
```

### Testing Risk Calculation

```python
# tests/unit/test_risk_policy.py

from opsorchestrion.core.risk_policy import calculate_risk_score

def test_production_has_higher_risk():
    prod_score = calculate_risk_score(
        environment="production",
        action_type="modify"
    )
    
    dev_score = calculate_risk_score(
        environment="development",
        action_type="modify"
    )
    
    assert prod_score > dev_score
```

---

## Integration Tests

### Testing Flow Execution

```python
# tests/integration/test_ci_failure_flow.py

def test_ci_failure_flow_end_to_end():
    event = IncomingEvent(
        event_type="ci_failure",
        source="jenkins",
        environment="staging",
        logs="Missing dependency: requests"
    )
    
    flow = CIFailureFlow()
    result = flow.kickoff(event)
    
    assert result.success == True
    assert "requirements.txt" in result.action_taken
```

---

## End-to-End Tests

### Testing Complete System

```python
# tests/e2e/test_full_workflow.py

def test_full_ci_failure_workflow():
    # 1. Send event to API
    response = requests.post(
        "http://localhost:8000/api/v1/events",
        json={
            "event_type": "ci_failure",
            "source": "jenkins",
            "environment": "staging"
        }
    )
    
    event_id = response.json()["event_id"]
    
    # 2. Wait for processing
    time.sleep(10)
    
    # 3. Check result
    result = requests.get(f"http://localhost:8000/api/v1/events/{event_id}")
    
    assert result.json()["status"] == "success"
```

---

## Running Tests

### Run All Tests

```bash
# Run all tests with coverage
pytest tests/ -v --cov=opsorchestrion --cov-report=html

# Run specific test file
pytest tests/unit/test_ci_agent.py -v

# Run tests matching pattern
pytest -k "test_risk" -v
```

### Continuous Integration

```yaml
# .github/workflows/test.yml

name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.11
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov
      
      - name: Run tests
        run: pytest tests/ -v --cov=opsorchestrion
```

---

**Next Steps:**
- [Contributing Guide](../CONTRIBUTING.md)
- [Development Setup](installation.md)
