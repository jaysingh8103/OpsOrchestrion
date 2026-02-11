# Tool Development Guide

## Table of Contents
- [Tool Architecture](#tool-architecture)
- [Creating Custom Tools](#creating-custom-tools)
- [Tool Best Practices](#tool-best-practices)
- [Testing Tools](#testing-tools)

---

## Tool Architecture

Tools are isolated, deterministic operations that agents can execute. Each tool runs in a Docker container with resource limits.

---

## Creating Custom Tools

### Step 1: Define Tool

```python
# tools/ansible_tool.py

from crewai_tools import tool
from opsorchestrion.core.logger import get_logger

logger = get_logger(__name__)

@tool("ansible_playbook_runner")
def run_ansible_playbook(playbook_path: str, inventory: str, extra_vars: dict = None) -> str:
    """
    Run an Ansible playbook.
    
    Args:
        playbook_path: Path to playbook YAML file
        inventory: Inventory file or host pattern
        extra_vars: Extra variables as dictionary
    
    Returns:
        Playbook execution output
    """
    import subprocess
    import json
    
    cmd = [
        "ansible-playbook",
        playbook_path,
        "-i", inventory
    ]
    
    if extra_vars:
        cmd.extend(["--extra-vars", json.dumps(extra_vars)])
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        logger.info("ansible_playbook_executed", playbook=playbook_path)
        return result.stdout
        
    except subprocess.TimeoutExpired:
        logger.error("ansible_playbook_timeout", playbook=playbook_path)
        raise
```

### Step 2: Add to Agent

```python
# agents/configuration_agent.py

from opsorchestrion.tools.ansible_tool import run_ansible_playbook

class ConfigurationAgent(BaseAgent):
    def __init__(self):
        tools = [run_ansible_playbook]
        super().__init__(tools=tools)
```

---

## Tool Best Practices

1. **Idempotent operations** - Safe to run multiple times
2. **Timeout limits** - Prevent hanging operations
3. **Error handling** - Return structured errors
4. **Logging** - Log all tool executions
5. **Validation** - Validate inputs before execution

---

## Testing Tools

```python
# tests/test_ansible_tool.py

def test_ansible_playbook_runner():
    result = run_ansible_playbook(
        playbook_path="test_playbook.yml",
        inventory="localhost,"
    )
    
    assert "PLAY RECAP" in result
```

---

**Next Steps:**
- [Multi-Agent System](agents.md)
- [Creating Custom Flows](custom_flows.md)
