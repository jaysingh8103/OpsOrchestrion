# Configuration Reference

## Table of Contents
- [Environment Variables](#environment-variables)
- [Risk Policy Configuration](#risk-policy-configuration)
- [Integration Settings](#integration-settings)
- [Advanced Configuration](#advanced-configuration)
- [Security Settings](#security-settings)

---

## Environment Variables

### Application Settings

```env
# Application Identity
APP_NAME=OpsOrchestrion
APP_VERSION=0.1.0
ENVIRONMENT=development  # development | staging | production
DEBUG=true               # Enable debug mode (disable in production)
LOG_LEVEL=INFO          # DEBUG | INFO | WARNING | ERROR | CRITICAL
```

### API Configuration

```env
# API Server
API_HOST=0.0.0.0                                    # Bind address
API_PORT=8000                                       # Port number
API_SECRET_KEY=your-secret-key-here-change-in-production  # JWT secret (CHANGE THIS!)
API_CORS_ORIGINS=["http://localhost:3000"]         # Allowed CORS origins
API_RATE_LIMIT=100                                  # Requests per minute per IP
```

**Security Note:** Generate a secure `API_SECRET_KEY`:
```bash
openssl rand -hex 32
```

### CrewAI & LLM Configuration

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key-here         # REQUIRED
OPENAI_MODEL=gpt-4                                  # gpt-4 | gpt-4-turbo | gpt-3.5-turbo
OPENAI_TEMPERATURE=0.7                              # 0.0 (deterministic) to 1.0 (creative)
OPENAI_MAX_TOKENS=2000                              # Max tokens per request

# CrewAI Settings
CREW_VERBOSE=true                                   # Enable detailed agent logging
CREW_MAX_ITERATIONS=5                               # Max iterations per agent
CREW_TIMEOUT=300                                    # Timeout in seconds
```

**Cost Optimization:**
- Use `gpt-3.5-turbo` for development/testing (cheaper)
- Use `gpt-4` for production (better reasoning)
- Adjust `OPENAI_MAX_TOKENS` to control costs

### Database Configuration

```env
# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/opsorchestrion
DATABASE_POOL_SIZE=10                               # Connection pool size
DATABASE_MAX_OVERFLOW=20                            # Max overflow connections
DATABASE_ECHO=false                                 # Log SQL queries (debug only)
DATABASE_SSL_MODE=prefer                            # disable | allow | prefer | require

# Connection String Format:
# postgresql://[user[:password]@][host][:port][/dbname][?param1=value1&...]
```

**Production Example:**
```env
DATABASE_URL=postgresql://opsorch_user:SecurePass123@db.example.com:5432/opsorchestrion?sslmode=require
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=40
```

### Redis Configuration

```env
# Redis Cache
REDIS_URL=redis://localhost:6379/0                 # Redis connection string
REDIS_TTL=3600                                      # Default TTL in seconds (1 hour)
REDIS_MAX_CONNECTIONS=50                            # Max connection pool size
REDIS_PASSWORD=                                     # Redis password (if auth enabled)

# Redis Sentinel (High Availability)
REDIS_SENTINEL_ENABLED=false
REDIS_SENTINEL_HOSTS=sentinel1:26379,sentinel2:26379,sentinel3:26379
REDIS_SENTINEL_MASTER=mymaster
```

---

## Risk Policy Configuration

### Risk Thresholds

```env
# Risk Scoring Thresholds (0-100)
RISK_AUTO_EXECUTE_THRESHOLD=30                      # Auto-execute if score < 30
RISK_REQUIRE_APPROVAL_THRESHOLD=70                  # Require approval if 30-70
RISK_BLOCK_THRESHOLD=90                             # Block action if score > 90

# Environment Risk Multipliers
RISK_PRODUCTION_MULTIPLIER=2.0                      # Double risk for production
RISK_STAGING_MULTIPLIER=1.2                         # 20% increase for staging
RISK_DEVELOPMENT_MULTIPLIER=0.8                     # 20% decrease for development
```

### Risk Calculation Factors

```env
# Action Type Weights (0.0 - 1.0)
RISK_WEIGHT_DELETE=1.0                              # Highest risk
RISK_WEIGHT_MODIFY=0.7                              # Medium-high risk
RISK_WEIGHT_CREATE=0.5                              # Medium risk
RISK_WEIGHT_READ=0.1                                # Lowest risk

# Blast Radius Weights
RISK_WEIGHT_MULTI_SERVICE=0.8                       # Affects multiple services
RISK_WEIGHT_SINGLE_SERVICE=0.4                      # Affects single service
RISK_WEIGHT_ISOLATED=0.2                            # Isolated change

# Time-Based Risk
RISK_BUSINESS_HOURS_MULTIPLIER=1.5                  # Higher risk during business hours
RISK_BUSINESS_HOURS_START=09                        # 9 AM
RISK_BUSINESS_HOURS_END=17                          # 5 PM
RISK_BUSINESS_TIMEZONE=UTC                          # Timezone for business hours
```

### Custom Risk Policies

Create `config/risk_policies.yaml`:

```yaml
policies:
  - name: "production_database_changes"
    conditions:
      environment: "production"
      resource_type: "database"
    risk_score: 95
    require_approval: true
    approvers:
      - "dba-team"
      - "platform-lead"
    
  - name: "staging_infrastructure"
    conditions:
      environment: "staging"
      event_type: "infra_drift"
    risk_score: 50
    require_approval: true
    approvers:
      - "devops-team"
  
  - name: "dev_ci_failures"
    conditions:
      environment: "development"
      event_type: "ci_failure"
    risk_score: 15
    require_approval: false
```

---

## Integration Settings

### n8n Workflow Automation

```env
# n8n Configuration
N8N_WEBHOOK_URL=http://localhost:5678/webhook       # n8n webhook endpoint
N8N_API_KEY=your-n8n-api-key                        # n8n API key
N8N_BASE_URL=http://localhost:5678                  # n8n base URL
N8N_BASIC_AUTH_USER=admin                           # n8n UI username
N8N_BASIC_AUTH_PASSWORD=admin                       # n8n UI password (CHANGE THIS!)
```

### Jenkins Integration

```env
# Jenkins CI/CD
JENKINS_URL=http://localhost:8080                   # Jenkins server URL
JENKINS_USER=admin                                  # Jenkins username
JENKINS_TOKEN=your-jenkins-api-token                # Jenkins API token
JENKINS_VERIFY_SSL=true                             # Verify SSL certificates
```

**Get Jenkins API Token:**
1. Login to Jenkins
2. Click your name → Configure
3. API Token → Add new Token
4. Copy token to `.env`

### GitHub Integration

```env
# GitHub
GITHUB_TOKEN=ghp_your_github_personal_access_token  # GitHub PAT
GITHUB_API_URL=https://api.github.com               # GitHub API endpoint
GITHUB_ORG=your-organization                        # Default organization
GITHUB_DEFAULT_BRANCH=main                          # Default branch name
```

**Create GitHub PAT:**
1. Settings → Developer settings → Personal access tokens
2. Generate new token (classic)
3. Scopes: `repo`, `workflow`, `write:packages`

### Docker Registry

```env
# Docker Configuration
DOCKER_REGISTRY_URL=docker.io                       # Registry URL
DOCKER_REGISTRY_USER=your-username                  # Registry username
DOCKER_REGISTRY_PASSWORD=your-password              # Registry password
DOCKER_REGISTRY_EMAIL=your-email@example.com        # Registry email

# Private Registry Example
DOCKER_REGISTRY_URL=registry.example.com:5000
```

### Kubernetes

```env
# Kubernetes Configuration
KUBECONFIG_PATH=/path/to/kubeconfig                 # Path to kubeconfig file
K8S_NAMESPACE=default                               # Default namespace
K8S_CONTEXT=production-cluster                      # kubectl context name
K8S_VERIFY_SSL=true                                 # Verify SSL certificates
```

**Multiple Clusters:**
```env
# Production
K8S_PROD_CONTEXT=prod-cluster
K8S_PROD_NAMESPACE=production

# Staging
K8S_STAGING_CONTEXT=staging-cluster
K8S_STAGING_NAMESPACE=staging
```

### Terraform

```env
# Terraform Configuration
TERRAFORM_WORKSPACE=default                         # Terraform workspace
TERRAFORM_BACKEND_TYPE=s3                           # Backend type (s3, gcs, azurerm)
TERRAFORM_STATE_BUCKET=my-terraform-state           # S3 bucket for state
TERRAFORM_STATE_REGION=us-east-1                    # AWS region
```

### Slack Notifications

```env
# Slack Integration
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
SLACK_CHANNEL=#devops-alerts                        # Default channel
SLACK_USERNAME=OpsOrchestrion                       # Bot username
SLACK_ICON_EMOJI=:robot_face:                       # Bot emoji
SLACK_MENTION_ON_FAILURE=@devops-oncall             # Mention on failures
```

**Create Slack Webhook:**
1. Go to https://api.slack.com/apps
2. Create New App → From scratch
3. Incoming Webhooks → Activate
4. Add New Webhook to Workspace
5. Copy Webhook URL

### PagerDuty

```env
# PagerDuty Integration
PAGERDUTY_API_KEY=your-pagerduty-api-key            # PagerDuty API key
PAGERDUTY_SERVICE_ID=your-service-id                # Service ID
PAGERDUTY_ESCALATION_POLICY=your-policy-id          # Escalation policy
```

### Datadog

```env
# Datadog Monitoring
DATADOG_API_KEY=your-datadog-api-key                # Datadog API key
DATADOG_APP_KEY=your-datadog-app-key                # Datadog application key
DATADOG_SITE=datadoghq.com                          # Datadog site (US: datadoghq.com, EU: datadoghq.eu)
```

---

## Advanced Configuration

### Memory Store

```env
# Memory Store Configuration
MEMORY_BACKEND=redis                                # redis | postgresql | hybrid
MEMORY_RETENTION_DAYS=90                            # Days to retain incident history
MEMORY_MAX_SIMILAR_INCIDENTS=10                     # Max similar incidents to return
MEMORY_SIMILARITY_THRESHOLD=0.75                    # Similarity score threshold (0.0-1.0)
MEMORY_EMBEDDING_MODEL=text-embedding-ada-002       # OpenAI embedding model
```

### Monitoring & Observability

```env
# Prometheus Metrics
PROMETHEUS_PORT=9090                                # Prometheus port
METRICS_ENABLED=true                                # Enable metrics export
METRICS_PATH=/metrics                               # Metrics endpoint path

# Structured Logging
LOG_FORMAT=json                                     # json | text
LOG_OUTPUT=stdout                                   # stdout | file
LOG_FILE_PATH=/var/log/opsorchestrion/app.log      # Log file path (if file output)
LOG_MAX_SIZE_MB=100                                 # Max log file size
LOG_BACKUP_COUNT=5                                  # Number of backup files

# Distributed Tracing
TRACING_ENABLED=false                               # Enable distributed tracing
JAEGER_AGENT_HOST=localhost                         # Jaeger agent host
JAEGER_AGENT_PORT=6831                              # Jaeger agent port
```

### Performance Tuning

```env
# Worker Configuration
WORKER_PROCESSES=4                                  # Number of worker processes
WORKER_THREADS=2                                    # Threads per worker
WORKER_TIMEOUT=300                                  # Worker timeout in seconds

# Queue Configuration
QUEUE_MAX_SIZE=1000                                 # Max queue size
QUEUE_BATCH_SIZE=10                                 # Batch processing size
QUEUE_POLL_INTERVAL=5                               # Poll interval in seconds

# Caching
CACHE_ENABLED=true                                  # Enable caching
CACHE_DEFAULT_TTL=3600                              # Default cache TTL (seconds)
CACHE_MAX_SIZE=1000                                 # Max cache entries
```

---

## Security Settings

### Authentication & Authorization

```env
# API Authentication
AUTH_ENABLED=true                                   # Enable authentication
AUTH_TYPE=api_key                                   # api_key | jwt | oauth2
API_KEY_HEADER=X-API-Key                            # API key header name

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key                  # JWT signing key
JWT_ALGORITHM=HS256                                 # JWT algorithm
JWT_EXPIRATION_MINUTES=60                           # Token expiration

# OAuth2 (Optional)
OAUTH2_PROVIDER=google                              # google | github | okta
OAUTH2_CLIENT_ID=your-client-id
OAUTH2_CLIENT_SECRET=your-client-secret
OAUTH2_REDIRECT_URI=http://localhost:8000/auth/callback
```

### Secrets Management

```env
# HashiCorp Vault
VAULT_ENABLED=false                                 # Enable Vault integration
VAULT_ADDR=http://localhost:8200                    # Vault server address
VAULT_TOKEN=your-vault-token                        # Vault token
VAULT_NAMESPACE=opsorchestrion                      # Vault namespace
VAULT_SECRET_PATH=secret/opsorchestrion             # Secret path

# AWS Secrets Manager
AWS_SECRETS_ENABLED=false
AWS_REGION=us-east-1
AWS_SECRET_NAME=opsorchestrion/secrets
```

### Network Security

```env
# TLS/SSL Configuration
TLS_ENABLED=false                                   # Enable TLS (production: true)
TLS_CERT_PATH=/path/to/cert.pem                     # TLS certificate path
TLS_KEY_PATH=/path/to/key.pem                       # TLS private key path
TLS_CA_CERT_PATH=/path/to/ca.pem                    # CA certificate path

# Network Policies
ALLOWED_IPS=0.0.0.0/0                               # Allowed IP ranges (comma-separated)
BLOCKED_IPS=                                        # Blocked IP ranges
```

### Audit Logging

```env
# Audit Configuration
AUDIT_ENABLED=true                                  # Enable audit logging
AUDIT_LOG_PATH=/var/log/opsorchestrion/audit.log   # Audit log file
AUDIT_LOG_RETENTION_DAYS=365                        # Audit log retention
AUDIT_LOG_SENSITIVE_FIELDS=false                    # Log sensitive fields (passwords, tokens)
```

---

## Configuration File Locations

```
opsorchestrion/
├── .env                          # Main environment configuration
├── config/
│   ├── risk_policies.yaml        # Custom risk policies
│   ├── integrations.yaml         # Integration configurations
│   ├── agents.yaml               # Agent configurations
│   └── logging.yaml              # Logging configuration
├── secrets/
│   ├── api_keys.enc              # Encrypted API keys
│   └── certificates/             # TLS certificates
└── monitoring/
    └── prometheus.yml            # Prometheus configuration
```

---

## Environment-Specific Configurations

### Development

```env
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=DEBUG
RISK_AUTO_EXECUTE_THRESHOLD=50    # More permissive
OPENAI_MODEL=gpt-3.5-turbo        # Cheaper model
```

### Staging

```env
ENVIRONMENT=staging
DEBUG=false
LOG_LEVEL=INFO
RISK_AUTO_EXECUTE_THRESHOLD=30
OPENAI_MODEL=gpt-4
TLS_ENABLED=true
```

### Production

```env
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=WARNING
RISK_AUTO_EXECUTE_THRESHOLD=20    # More conservative
RISK_PRODUCTION_MULTIPLIER=2.5    # Higher risk multiplier
OPENAI_MODEL=gpt-4
TLS_ENABLED=true
AUTH_ENABLED=true
AUDIT_ENABLED=true
METRICS_ENABLED=true
```

---

## Validation

Validate your configuration:

```bash
# Check environment variables
python scripts/validate_config.py

# Test database connection
python scripts/test_db_connection.py

# Verify integrations
python scripts/test_integrations.py
```

---

**Next Steps:**
- [Installation Guide](installation.md)
- [Deployment Guide](deployment.md)
- [Security Best Practices](../README.md#enterprise-security)
