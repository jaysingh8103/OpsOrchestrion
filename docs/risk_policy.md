# Risk Policy Engine

## Table of Contents
- [Overview](#overview)
- [Risk Calculation](#risk-calculation)
- [Policy Configuration](#policy-configuration)
- [Approval Workflows](#approval-workflows)
- [Custom Policies](#custom-policies)
- [Audit & Compliance](#audit--compliance)

---

## Overview

The **Risk Policy Engine** is the governance layer that ensures safe, controlled execution of remediation actions. It calculates risk scores and enforces policies to prevent dangerous operations in production environments.

### Core Principles

1. **Safety First** - Block high-risk actions automatically
2. **Transparency** - All decisions logged and auditable
3. **Flexibility** - Configurable policies per organization
4. **Learning** - Risk scores improve with historical data

---

## Risk Calculation

### Risk Score Formula

```python
def calculate_risk_score(event: Event, action: Action) -> int:
    """
    Calculate risk score (0-100) for a proposed action.
    
    Components:
    - Environment factor (0-40 points)
    - Action type factor (0-30 points)
    - Blast radius factor (0-20 points)
    - Historical success rate (0-10 points)
    """
    
    # 1. Environment factor
    env_scores = {
        "production": 40,
        "staging": 25,
        "qa": 15,
        "development": 10
    }
    env_score = env_scores[event.environment]
    
    # 2. Action type factor
    action_scores = {
        "delete": 30,
        "modify": 20,
        "create": 10,
        "read": 5
    }
    action_score = action_scores[action.type]
    
    # 3. Blast radius factor
    blast_radius = calculate_blast_radius(action)
    # blast_radius = 0-20 based on affected services
    
    # 4. Historical success rate
    success_rate = get_historical_success_rate(action.pattern)
    historical_risk = 10 - (success_rate * 10)
    
    # Total score
    total_score = env_score + action_score + blast_radius + historical_risk
    
    # Apply multipliers
    if is_business_hours():
        total_score *= 1.5
    
    return min(int(total_score), 100)
```

### Risk Factors Breakdown

#### 1. Environment Factor (0-40 points)

| Environment | Base Score | Multiplier | Reasoning |
|-------------|-----------|------------|-----------|
| **Production** | 40 | 2.0x | Highest impact, customer-facing |
| **Staging** | 25 | 1.2x | Pre-production, testing environment |
| **QA** | 15 | 1.0x | Testing only, isolated |
| **Development** | 10 | 0.8x | Lowest risk, developer sandbox |

#### 2. Action Type Factor (0-30 points)

| Action Type | Score | Examples |
|-------------|-------|----------|
| **Delete** | 30 | Drop database, delete resources |
| **Modify** | 20 | Update configs, change permissions |
| **Create** | 10 | Add resources, create backups |
| **Read** | 5 | Query data, view logs |

#### 3. Blast Radius Factor (0-20 points)

```python
def calculate_blast_radius(action: Action) -> int:
    """Calculate impact scope."""
    
    affected_services = action.get_affected_services()
    affected_users = action.get_affected_users()
    
    if affected_services > 10 or affected_users > 1000:
        return 20  # High blast radius
    elif affected_services > 3 or affected_users > 100:
        return 12  # Medium blast radius
    elif affected_services > 1 or affected_users > 10:
        return 6   # Low blast radius
    else:
        return 2   # Minimal blast radius
```

#### 4. Historical Success Rate (0-10 points)

```python
def get_historical_success_rate(pattern: str) -> float:
    """Get success rate from memory store."""
    
    similar_incidents = memory_store.find_similar(pattern)
    
    if not similar_incidents:
        return 0.5  # Default 50% confidence
    
    total = len(similar_incidents)
    successful = sum(1 for i in similar_incidents if i.success)
    
    return successful / total
```

---

## Policy Configuration

### Default Thresholds

```env
# Risk score thresholds (0-100)
RISK_AUTO_EXECUTE_THRESHOLD=30      # Auto-execute if score < 30
RISK_REQUIRE_APPROVAL_THRESHOLD=70  # Require approval if 30-70
RISK_BLOCK_THRESHOLD=90             # Block if score > 90
```

### Decision Matrix

```mermaid
graph TD
    A[Calculate Risk Score] --> B{Score < 30?}
    B -->|Yes| C[Auto-Execute]
    B -->|No| D{Score < 70?}
    D -->|Yes| E[Request Approval]
    D -->|No| F{Score < 90?}
    F -->|Yes| G[Require Multi-Approval]
    F -->|No| H[Block Action]
    
    C --> I[Execute Action]
    E --> J{Approved?}
    J -->|Yes| I
    J -->|No| K[Cancel]
    G --> L{2+ Approvals?}
    L -->|Yes| I
    L -->|No| K
    H --> K
```

### Environment-Specific Policies

```yaml
# config/risk_policies.yaml

environments:
  production:
    auto_execute_threshold: 20      # More conservative
    require_approval_threshold: 60
    block_threshold: 85
    business_hours_multiplier: 2.0  # Double risk during business hours
    
  staging:
    auto_execute_threshold: 35
    require_approval_threshold: 75
    block_threshold: 90
    business_hours_multiplier: 1.2
    
  development:
    auto_execute_threshold: 50      # More permissive
    require_approval_threshold: 80
    block_threshold: 95
    business_hours_multiplier: 1.0
```

---

## Approval Workflows

### Approval Request Flow

```mermaid
sequenceDiagram
    participant Agent
    participant RiskEngine
    participant n8n
    participant Slack
    participant Approver
    participant API
    
    Agent->>RiskEngine: Submit action for review
    RiskEngine->>RiskEngine: Calculate risk score
    
    alt Score < 30
        RiskEngine->>Agent: Auto-approved
    else Score 30-70
        RiskEngine->>n8n: Create approval request
        n8n->>Slack: Post approval message
        Approver->>Slack: Click Approve/Reject
        Slack->>n8n: Webhook callback
        n8n->>API: POST /api/v1/approvals
        API->>RiskEngine: Update approval status
        RiskEngine->>Agent: Approved/Rejected
    else Score > 70
        RiskEngine->>Agent: Blocked (too risky)
    end
```

### Approval Request Format

```json
{
  "approval_id": "apr_abc123",
  "event_id": "evt_xyz789",
  "event_type": "infra_drift",
  "environment": "production",
  "risk_score": 65,
  "root_cause": "Security group rules modified outside Terraform",
  "recommended_action": "Run terraform apply to restore managed state",
  "estimated_impact": "Will update security group sg-abc123 in production VPC",
  "blast_radius": "Affects 3 services, ~500 users",
  "rollback_plan": "Terraform state backup available, can rollback in 2 minutes",
  "requires_approval": true,
  "approvers_required": 1,
  "timeout_minutes": 60
}
```

### Slack Approval Message

```
🚨 **Approval Required: Infrastructure Drift**

**Environment:** Production
**Risk Score:** 65/100 (Medium Risk)

**Root Cause:**
Security group rules modified outside Terraform

**Proposed Action:**
Run `terraform apply` to restore managed state

**Impact:**
- Affects security group `sg-abc123`
- 3 services impacted
- ~500 users potentially affected

**Rollback Plan:**
Terraform state backup available, 2-minute rollback

⏱️ **Timeout:** 60 minutes

[✅ Approve] [❌ Reject] [💬 Comment]
```

### Multi-Level Approval

For high-risk actions (score 70-90):

```python
approval_config = {
    "risk_score_range": (70, 90),
    "approvers_required": 2,
    "approver_roles": ["platform-lead", "security-team"],
    "timeout_minutes": 120,
    "escalation_policy": "page_oncall_after_30_min"
}
```

---

## Custom Policies

### Policy Definition

```yaml
# config/custom_policies.yaml

policies:
  - name: "production_database_changes"
    description: "Any database changes in production require DBA approval"
    conditions:
      environment: "production"
      resource_type: "database"
      action_type: ["modify", "delete"]
    risk_score: 95
    require_approval: true
    approvers:
      - role: "dba-team"
        required: true
      - role: "platform-lead"
        required: true
    timeout_minutes: 240
    
  - name: "staging_auto_remediation"
    description: "Auto-remediate common issues in staging"
    conditions:
      environment: "staging"
      event_type: "ci_failure"
      root_cause_pattern: "missing_dependency|syntax_error"
    risk_score: 15
    require_approval: false
    
  - name: "production_off_hours"
    description: "Production changes outside business hours need approval"
    conditions:
      environment: "production"
      time_range:
        start: "18:00"
        end: "08:00"
        timezone: "UTC"
    risk_score_modifier: -10  # Reduce risk outside business hours
    require_approval: true
    
  - name: "security_critical"
    description: "Security-related changes always require security team approval"
    conditions:
      tags: ["security", "compliance"]
    risk_score: 90
    require_approval: true
    approvers:
      - role: "security-team"
        required: true
    block_auto_execute: true
```

### Policy Evaluation

```python
class PolicyEngine:
    def evaluate_policies(self, event: Event, action: Action) -> PolicyDecision:
        """Evaluate all policies and return decision."""
        
        applicable_policies = []
        
        for policy in self.policies:
            if self.matches_conditions(policy, event, action):
                applicable_policies.append(policy)
        
        if not applicable_policies:
            # Use default risk calculation
            return self.default_decision(event, action)
        
        # Apply most restrictive policy
        most_restrictive = max(applicable_policies, key=lambda p: p.risk_score)
        
        return PolicyDecision(
            risk_score=most_restrictive.risk_score,
            require_approval=most_restrictive.require_approval,
            approvers=most_restrictive.approvers,
            timeout=most_restrictive.timeout_minutes
        )
```

---

## Audit & Compliance

### Audit Logging

All risk decisions are logged:

```python
audit_log = {
    "timestamp": "2026-02-11T22:30:00Z",
    "event_id": "evt_abc123",
    "action": "terraform_apply",
    "environment": "production",
    "risk_score": 65,
    "decision": "require_approval",
    "policy_applied": "production_infrastructure_changes",
    "approver": "john.doe@example.com",
    "approval_time": "2026-02-11T22:35:00Z",
    "execution_result": "success",
    "duration_seconds": 45.2
}
```

### Compliance Reports

Generate compliance reports:

```python
# Monthly risk report
report = {
    "period": "2026-02",
    "total_events": 1250,
    "auto_executed": 875,  # 70%
    "required_approval": 325,  # 26%
    "blocked": 50,  # 4%
    "avg_risk_score": 32.5,
    "approval_rate": 0.95,  # 95% of approvals granted
    "avg_approval_time_minutes": 12.3
}
```

### SOC 2 Compliance

```yaml
soc2_controls:
  - control: "CC6.1 - Logical Access"
    implementation: "Risk-based approval workflows with audit logging"
    evidence: "Approval logs in PostgreSQL with immutable timestamps"
    
  - control: "CC7.2 - Change Management"
    implementation: "All production changes require approval"
    evidence: "Risk policy engine enforces approval for risk score > 30"
    
  - control: "CC7.3 - Quality Assurance"
    implementation: "Automated verification after remediation"
    evidence: "Verification results stored in incidents table"
```

---

## Risk Policy Best Practices

### 1. Start Conservative

```yaml
# Initial deployment
production:
  auto_execute_threshold: 15  # Very conservative
  require_approval_threshold: 50
  
# After 30 days of data
production:
  auto_execute_threshold: 25  # Slightly more permissive
  require_approval_threshold: 65
```

### 2. Use Gradual Rollout

```python
# Phase 1: Observation only (no auto-execution)
RISK_AUTO_EXECUTE_THRESHOLD=0  # Require approval for everything

# Phase 2: Auto-execute low-risk only
RISK_AUTO_EXECUTE_THRESHOLD=20

# Phase 3: Normal operation
RISK_AUTO_EXECUTE_THRESHOLD=30
```

### 3. Monitor and Adjust

```python
# Track false positives/negatives
metrics = {
    "false_positives": 5,  # Blocked safe actions
    "false_negatives": 2,  # Auto-executed risky actions
    "total_decisions": 1000
}

# Adjust thresholds based on data
if metrics["false_positives"] > 10:
    RISK_AUTO_EXECUTE_THRESHOLD += 5  # More permissive
```

### 4. Document Exceptions

```yaml
exceptions:
  - event_id: "evt_xyz789"
    reason: "Emergency hotfix approved by CTO"
    approved_by: "cto@example.com"
    override_risk_score: 95
    executed: true
    timestamp: "2026-02-11T22:00:00Z"
```

---

**Next Steps:**
- [Memory Store Design](memory.md)
- [Monitoring & Observability](monitoring.md)
- [Troubleshooting](troubleshooting.md)
