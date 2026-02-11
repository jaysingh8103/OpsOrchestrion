# Architecture Deep Dive

## Table of Contents
- [System Overview](#system-overview)
- [Component Architecture](#component-architecture)
- [Data Flow](#data-flow)
- [Design Patterns](#design-patterns)
- [Scalability & Performance](#scalability--performance)
- [Security Architecture](#security-architecture)

---

## System Overview

OpsOrchestrion is built on a **layered microservices architecture** that separates concerns across ingestion, intelligence, governance, execution, and persistence layers.

### High-Level Architecture

```mermaid
graph TB
    subgraph "External World"
        A[CI/CD Systems]
        B[Cloud Providers]
        C[Monitoring Tools]
        D[Security Scanners]
    end
    
    subgraph "Ingestion Layer"
        E[n8n Workflows]
        F[FastAPI Gateway]
        G[Event Router]
    end
    
    subgraph "Intelligence Layer"
        H[CrewAI Flow Engine]
        I[CI/CD Agent]
        J[Infrastructure Agent]
        K[Kubernetes Agent]
    end
    
    subgraph "Governance Layer"
        L[Risk Policy Engine]
        M[Approval Workflow]
    end
    
    subgraph "Execution Layer"
        N[Docker Tools]
        O[Terraform Tools]
        P[Kubernetes Tools]
        Q[Git Tools]
    end
    
    subgraph "Data Layer"
        R[(PostgreSQL)]
        S[(Redis Cache)]
        T[Memory Store]
    end
    
    subgraph "Observability Layer"
        U[Prometheus]
        V[Grafana]
        W[Structured Logs]
    end
    
    A & B & C & D --> E
    E --> F
    F --> G
    G --> H
    H --> I & J & K
    I & J & K --> L
    L --> M
    M --> N & O & P & Q
    N & O & P & Q --> T
    T --> R & S
    H & I & J & K & L --> W
    W --> U
    U --> V
```

---

## Component Architecture

### 1. Ingestion Layer

#### n8n Workflow Automation
- **Purpose**: Receive webhooks from external systems
- **Technology**: n8n (fair-code workflow automation)
- **Responsibilities**:
  - Webhook endpoint management
  - Event normalization
  - Data enrichment
  - Routing to API gateway

**Example n8n Workflow:**
```
Webhook Trigger → Validate Payload → Enrich Metadata → HTTP Request to API → Send Notification
```

#### FastAPI Gateway
- **Purpose**: Main API entry point
- **Technology**: FastAPI + Pydantic
- **Responsibilities**:
  - Request validation
  - Authentication/authorization
  - Rate limiting
  - Event ID generation
  - Response formatting

**Key Endpoints:**
- `POST /api/v1/events` - Ingest events
- `GET /api/v1/events/{event_id}` - Get event status
- `POST /api/v1/approvals` - Submit approval decisions
- `GET /health` - Health check
- `GET /metrics` - Prometheus metrics

#### Event Router
- **Purpose**: Map event types to orchestration flows
- **Technology**: Python
- **Responsibilities**:
  - Event type detection
  - Flow class resolution
  - Flow registry management

---

### 2. Intelligence Layer

#### CrewAI Flow Engine
- **Purpose**: Orchestrate multi-agent workflows
- **Technology**: CrewAI Flow
- **Responsibilities**:
  - Dynamic workflow coordination
  - Agent task assignment
  - State management
  - Error handling and retries

**Flow Lifecycle:**
```python
@start()
def receive_event(self, event: IncomingEvent):
    # Initialize flow state
    
@listen(receive_event)
def analyze_incident(self):
    # Run AI agents for analysis
    
@listen(analyze_incident)
def assess_risk(self):
    # Calculate risk score
    
@router(assess_risk)
def decide_action(self):
    # Route based on risk score
    
@listen(decide_action)
def execute_remediation(self):
    # Execute tools
    
@listen(execute_remediation)
def verify_resolution(self):
    # Verify success
```

#### Multi-Agent System

**CI/CD Agent**
- **Role**: Build and deployment expert
- **Capabilities**:
  - Analyze build logs
  - Identify dependency issues
  - Fix configuration errors
  - Trigger rebuilds

**Infrastructure Agent**
- **Role**: Infrastructure reliability engineer
- **Capabilities**:
  - Detect drift
  - Analyze Terraform state
  - Plan remediation
  - Apply infrastructure changes

**Kubernetes Agent**
- **Role**: Container orchestration specialist
- **Capabilities**:
  - Diagnose pod failures
  - Analyze resource constraints
  - Scale deployments
  - Update configurations

**Agent Architecture:**
```python
class BaseAgent:
    def __init__(self, tools: List[Tool]):
        self.tools = tools
        self.llm = ChatOpenAI(model="gpt-4")
    
    def create_agent(self) -> Agent:
        return Agent(
            role=self.role,
            goal=self.goal,
            backstory=self.backstory,
            tools=self.tools,
            llm=self.llm,
            verbose=True
        )
```

---

### 3. Governance Layer

#### Risk Policy Engine

**Risk Calculation Algorithm:**
```python
def calculate_risk_score(event: Event, action: Action) -> int:
    base_score = 0
    
    # Environment factor (0-40 points)
    env_score = {
        "production": 40,
        "staging": 25,
        "development": 10
    }[event.environment]
    
    # Action type factor (0-30 points)
    action_score = {
        "delete": 30,
        "modify": 20,
        "create": 10,
        "read": 5
    }[action.type]
    
    # Blast radius factor (0-20 points)
    blast_radius = calculate_blast_radius(action)
    
    # Historical success rate (0-10 points)
    historical_risk = 10 - (success_rate * 10)
    
    total_score = env_score + action_score + blast_radius + historical_risk
    
    return min(total_score, 100)
```

**Policy Decision Tree:**
```
Risk Score < 30  → Auto-Execute
Risk Score 30-70 → Request Approval
Risk Score > 70  → Block Action
```

#### Approval Workflow

**Approval Request Flow:**
```mermaid
sequenceDiagram
    participant Agent
    participant PolicyEngine
    participant n8n
    participant Slack
    participant Human
    participant API
    
    Agent->>PolicyEngine: Submit action for review
    PolicyEngine->>PolicyEngine: Calculate risk score
    PolicyEngine->>n8n: Send approval request
    n8n->>Slack: Post approval message
    Human->>Slack: Click Approve/Reject
    Slack->>n8n: Webhook callback
    n8n->>API: Submit approval decision
    API->>Agent: Resume execution
```

---

### 4. Execution Layer

#### Tool Architecture

**Tool Isolation:**
- Each tool runs in isolated Docker container
- Resource limits enforced (CPU, memory, timeout)
- Network policies restrict access
- Temporary file systems for security

**Tool Interface:**
```python
class BaseTool:
    def __init__(self, config: ToolConfig):
        self.config = config
        self.logger = get_logger(__name__)
    
    def execute(self, command: str, **kwargs) -> ToolResult:
        # Validate inputs
        # Run in isolated container
        # Capture output
        # Return structured result
        pass
    
    def verify(self, result: ToolResult) -> bool:
        # Verify execution success
        pass
```

**Available Tools:**

| Tool | Purpose | Technology |
|------|---------|-----------|
| **DockerTool** | Container operations | Docker SDK |
| **TerraformTool** | Infrastructure changes | Terraform CLI |
| **KubernetesTool** | K8s operations | kubectl + Python client |
| **GitTool** | Version control | GitPython |
| **ShellTool** | Shell commands | subprocess (restricted) |

---

### 5. Data Layer

#### PostgreSQL Schema

```sql
-- Events table
CREATE TABLE events (
    event_id UUID PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    source VARCHAR(50) NOT NULL,
    environment VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL,
    risk_score INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Incidents table (processed events)
CREATE TABLE incidents (
    incident_id UUID PRIMARY KEY,
    event_id UUID REFERENCES events(event_id),
    root_cause TEXT,
    recommended_action TEXT,
    action_taken TEXT,
    verification_passed BOOLEAN,
    resolution_time_seconds FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Memory store (incident patterns)
CREATE TABLE memory_store (
    memory_id UUID PRIMARY KEY,
    incident_pattern TEXT,
    resolution_pattern TEXT,
    success_count INTEGER DEFAULT 0,
    failure_count INTEGER DEFAULT 0,
    avg_resolution_time FLOAT,
    embedding VECTOR(1536),  -- OpenAI embedding
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Approvals table
CREATE TABLE approvals (
    approval_id UUID PRIMARY KEY,
    event_id UUID REFERENCES events(event_id),
    risk_score INTEGER,
    approved BOOLEAN,
    approver VARCHAR(100),
    comments TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### Redis Cache Structure

```
# Event status cache
event:{event_id}:status → "analyzing"
event:{event_id}:progress → "50%"

# Agent state cache
flow:{flow_id}:state → {serialized_state}

# Rate limiting
ratelimit:{ip_address} → request_count
TTL: 60 seconds

# Memory store cache
memory:similar:{hash} → [incident_ids]
TTL: 3600 seconds
```

---

## Data Flow

### Complete Event Processing Flow

```mermaid
sequenceDiagram
    participant External as External System
    participant n8n
    participant API as FastAPI
    participant Router as Event Router
    participant Flow as CrewAI Flow
    participant Agent as AI Agent
    participant Policy as Risk Engine
    participant Tool as DevOps Tool
    participant DB as PostgreSQL
    participant Cache as Redis
    
    External->>n8n: Webhook (incident)
    n8n->>API: POST /api/v1/events
    API->>DB: Store event (status: received)
    API->>Router: Route event
    Router->>Flow: Initialize flow
    Flow->>Agent: Analyze incident
    Agent->>Cache: Check similar incidents
    Agent->>Agent: LLM analysis
    Agent->>Flow: Return root cause
    Flow->>Policy: Calculate risk score
    Policy->>DB: Store risk score
    
    alt Risk Score < 30
        Policy->>Flow: Auto-execute
    else Risk Score 30-70
        Policy->>n8n: Request approval
        n8n->>Policy: Approval received
        Policy->>Flow: Execute
    else Risk Score > 70
        Policy->>Flow: Block action
    end
    
    Flow->>Tool: Execute remediation
    Tool->>Tool: Run in container
    Tool->>Flow: Return result
    Flow->>Tool: Verify success
    Tool->>Flow: Verification result
    Flow->>DB: Store execution result
    Flow->>Cache: Update memory store
    Flow->>n8n: Send notification
```

---

## Design Patterns

### 1. Event-Driven Architecture
- **Pattern**: Asynchronous event processing
- **Benefits**: Decoupling, scalability, resilience
- **Implementation**: n8n webhooks + FastAPI async handlers

### 2. Multi-Agent Pattern
- **Pattern**: Specialized agents with domain expertise
- **Benefits**: Separation of concerns, parallel processing
- **Implementation**: CrewAI agents with specific roles

### 3. Policy-Based Governance
- **Pattern**: Declarative risk policies
- **Benefits**: Centralized control, auditability
- **Implementation**: Risk policy engine with configurable thresholds

### 4. Circuit Breaker
- **Pattern**: Fault isolation and graceful degradation
- **Benefits**: Prevents cascade failures
- **Implementation**: Tool execution with timeout and retry logic

### 5. Repository Pattern
- **Pattern**: Data access abstraction
- **Benefits**: Testability, flexibility
- **Implementation**: Database repositories for events, incidents, memory

### 6. Strategy Pattern
- **Pattern**: Interchangeable algorithms
- **Benefits**: Flexibility, extensibility
- **Implementation**: Different risk calculation strategies per environment

---

## Scalability & Performance

### Horizontal Scaling

**API Layer:**
- Multiple FastAPI instances behind load balancer
- Stateless design for easy scaling
- Session affinity not required

**Agent Layer:**
- Parallel flow execution
- Agent instances scale independently
- Queue-based task distribution

**Database Layer:**
- PostgreSQL read replicas for queries
- Redis cluster for distributed caching
- Connection pooling

### Performance Optimizations

**Caching Strategy:**
```
L1: In-memory cache (per process)
L2: Redis cache (shared)
L3: PostgreSQL (persistent)
```

**Query Optimization:**
- Indexed columns: event_id, event_type, environment, created_at
- Materialized views for analytics
- Query result caching

**Async Processing:**
- All I/O operations are async
- Background tasks for non-critical operations
- Batch processing for bulk operations

---

## Security Architecture

### Defense in Depth

**Layer 1: Network Security**
- TLS encryption for all communications
- Network policies in Kubernetes
- Firewall rules

**Layer 2: Authentication & Authorization**
- API key authentication
- JWT tokens for sessions
- Role-based access control (RBAC)

**Layer 3: Application Security**
- Input validation (Pydantic)
- SQL injection prevention (SQLAlchemy ORM)
- Command injection prevention (parameterized commands)

**Layer 4: Execution Security**
- Isolated Docker containers
- Resource limits
- Read-only file systems
- Restricted network access

**Layer 5: Data Security**
- Encryption at rest (database)
- Encryption in transit (TLS)
- Secrets management (Vault/AWS Secrets Manager)

**Layer 6: Audit & Monitoring**
- Comprehensive audit logging
- Anomaly detection
- Security event monitoring

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **API** | FastAPI | High-performance async API |
| **Orchestration** | CrewAI Flow | Multi-agent workflows |
| **AI** | OpenAI GPT-4 | Intelligent analysis |
| **Database** | PostgreSQL 15 | Relational data storage |
| **Cache** | Redis 7 | In-memory caching |
| **Automation** | n8n | Workflow automation |
| **Containers** | Docker | Tool isolation |
| **Orchestration** | Kubernetes | Container orchestration |
| **IaC** | Terraform | Infrastructure as code |
| **Monitoring** | Prometheus + Grafana | Metrics and dashboards |
| **Logging** | Structlog | Structured logging |

---

**Next Steps:**
- [Multi-Agent System](agents.md)
- [Risk Policy Engine](risk_policy.md)
- [Memory Store Design](memory.md)
