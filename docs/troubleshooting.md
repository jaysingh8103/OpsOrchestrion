# Troubleshooting Guide

## Table of Contents
- [Common Issues](#common-issues)
- [Installation Problems](#installation-problems)
- [Runtime Errors](#runtime-errors)
- [Integration Issues](#integration-issues)
- [Performance Problems](#performance-problems)
- [Debugging Tips](#debugging-tips)

---

## Common Issues

### Issue: Events Not Being Processed

**Symptoms:**
- Events sent to API but no processing occurs
- Event status stuck on "received"
- No agent activity in logs

**Diagnosis:**
```bash
# Check API logs
docker-compose logs -f api

# Check event status
curl http://localhost:8000/api/v1/events/{event_id}

# Check database
docker exec -it opsorchestrion-postgres psql -U postgres -d opsorchestrion
SELECT * FROM events WHERE status = 'received' ORDER BY created_at DESC LIMIT 10;
```

**Solutions:**

1. **Check Event Router Registration**
```python
# Verify event type is registered
from opsorchestrion.api.router import event_router
print(event_router.get_supported_events())
```

2. **Verify OpenAI API Key**
```bash
# Test OpenAI connection
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

3. **Check Worker Processes**
```bash
# Restart API service
docker-compose restart api
```

---

### Issue: High Risk Scores Blocking Actions

**Symptoms:**
- All actions require approval or are blocked
- Risk scores consistently > 70

**Diagnosis:**
```python
# Check risk calculation
from opsorchestrion.core.risk_policy import calculate_risk_score
score = calculate_risk_score(event, action)
print(f"Risk score: {score}")
```

**Solutions:**

1. **Adjust Risk Thresholds**
```env
# In .env file
RISK_AUTO_EXECUTE_THRESHOLD=40  # Increase from 30
RISK_REQUIRE_APPROVAL_THRESHOLD=80  # Increase from 70
```

2. **Check Environment Multipliers**
```env
# Reduce production multiplier
RISK_PRODUCTION_MULTIPLIER=1.5  # Reduce from 2.0
```

3. **Review Custom Policies**
```bash
# Check for overly restrictive policies
cat config/risk_policies.yaml
```

---

### Issue: Approval Requests Not Received

**Symptoms:**
- Approval required but no Slack notification
- Approval workflow stuck

**Diagnosis:**
```bash
# Check n8n logs
docker-compose logs -f n8n

# Test Slack webhook
curl -X POST $SLACK_WEBHOOK_URL \
  -H 'Content-Type: application/json' \
  -d '{"text":"Test message"}'
```

**Solutions:**

1. **Verify n8n Workflow Active**
```bash
# Access n8n UI
open http://localhost:5678

# Check workflow status (should be "Active")
```

2. **Check Slack Webhook URL**
```env
# Verify in .env
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

3. **Test n8n Webhook**
```bash
curl -X POST http://localhost:5678/webhook/approval \
  -H 'Content-Type: application/json' \
  -d '{
    "event_id": "test_123",
    "risk_score": 65,
    "action": "Test action"
  }'
```

---

## Installation Problems

### Issue: Docker Compose Fails to Start

**Error:**
```
ERROR: Version in "./docker-compose.yml" is unsupported
```

**Solution:**
```bash
# Check Docker Compose version
docker-compose version

# Upgrade Docker Compose
sudo apt-get update
sudo apt-get install docker-compose-plugin

# Use new syntax
docker compose up -d  # Without hyphen
```

---

### Issue: Port Already in Use

**Error:**
```
Error starting userland proxy: listen tcp4 0.0.0.0:8000: bind: address already in use
```

**Solution:**
```bash
# Find process using port
sudo lsof -i :8000

# Kill process
kill -9 <PID>

# Or change port in docker-compose.yml
ports:
  - "8001:8000"
```

---

### Issue: Database Connection Failed

**Error:**
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solutions:**

1. **Check PostgreSQL Running**
```bash
docker-compose ps postgres
# Should show "Up"
```

2. **Verify Connection String**
```bash
# Check .env
echo $DATABASE_URL

# Should be: postgresql://user:password@host:port/dbname
```

3. **Check PostgreSQL Logs**
```bash
docker-compose logs postgres

# Look for errors
```

4. **Restart PostgreSQL**
```bash
docker-compose restart postgres
```

---

## Runtime Errors

### Issue: OpenAI API Rate Limit

**Error:**
```
RateLimitError: Rate limit reached for gpt-4
```

**Solutions:**

1. **Use GPT-3.5-Turbo (Cheaper)**
```env
OPENAI_MODEL=gpt-3.5-turbo
```

2. **Implement Exponential Backoff**
```python
# Already implemented in base agent
# Adjust retry settings
OPENAI_MAX_RETRIES=5
OPENAI_RETRY_DELAY=2
```

3. **Upgrade OpenAI Plan**
- Visit https://platform.openai.com/account/billing

---

### Issue: Agent Timeout

**Error:**
```
TimeoutError: Agent execution exceeded 300 seconds
```

**Solutions:**

1. **Increase Timeout**
```env
CREW_TIMEOUT=600  # Increase to 10 minutes
```

2. **Optimize Agent Prompts**
```python
# Make prompts more concise
# Reduce context size
```

3. **Use Faster Model**
```env
OPENAI_MODEL=gpt-3.5-turbo  # Faster than gpt-4
```

---

### Issue: Memory Store Slow Queries

**Symptoms:**
- Slow similarity searches
- High database CPU usage

**Solutions:**

1. **Check Vector Index**
```sql
-- Verify index exists
\d memory_store

-- Recreate index if missing
CREATE INDEX idx_embedding ON memory_store 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

2. **Increase Cache TTL**
```env
REDIS_TTL=7200  # Increase to 2 hours
```

3. **Limit Search Results**
```env
MEMORY_MAX_SIMILAR_INCIDENTS=5  # Reduce from 10
```

---

## Integration Issues

### Issue: Jenkins Integration Not Working

**Symptoms:**
- Jenkins events not triggering flows
- Authentication errors

**Solutions:**

1. **Verify Jenkins Token**
```bash
# Test Jenkins API
curl -u $JENKINS_USER:$JENKINS_TOKEN \
  http://localhost:8080/api/json
```

2. **Check Jenkins Webhook Configuration**
```
Jenkins → Configure → Build Triggers → Generic Webhook Trigger
URL: http://opsorchestrion:8000/api/v1/events
```

3. **Enable CSRF Protection Bypass**
```groovy
// In Jenkins script console
import jenkins.model.Jenkins
Jenkins.instance.setCrumbIssuer(null)
```

---

### Issue: Kubernetes Tool Fails

**Error:**
```
kubernetes.client.exceptions.ApiException: Unauthorized
```

**Solutions:**

1. **Verify Kubeconfig**
```bash
# Test kubectl access
kubectl get pods

# Check kubeconfig path
echo $KUBECONFIG_PATH
```

2. **Check Service Account Permissions**
```yaml
# Ensure service account has required permissions
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: opsorchestrion
rules:
  - apiGroups: [""]
    resources: ["pods", "services", "deployments"]
    verbs: ["get", "list", "update", "patch"]
```

3. **Use In-Cluster Config**
```python
# If running in Kubernetes
from kubernetes import config
config.load_incluster_config()
```

---

## Performance Problems

### Issue: High Memory Usage

**Symptoms:**
- API container using > 2GB RAM
- OOMKilled errors

**Solutions:**

1. **Limit Worker Processes**
```env
WORKER_PROCESSES=2  # Reduce from 4
```

2. **Set Memory Limits**
```yaml
# In docker-compose.yml
services:
  api:
    deploy:
      resources:
        limits:
          memory: 2G
```

3. **Clear Redis Cache**
```bash
docker exec -it opsorchestrion-redis redis-cli FLUSHDB
```

---

### Issue: Slow API Response Times

**Symptoms:**
- API requests taking > 5 seconds
- Timeout errors

**Solutions:**

1. **Enable Caching**
```env
CACHE_ENABLED=true
CACHE_DEFAULT_TTL=3600
```

2. **Optimize Database Queries**
```sql
-- Add missing indexes
CREATE INDEX idx_event_id ON events(event_id);
CREATE INDEX idx_created_at ON events(created_at DESC);
```

3. **Use Connection Pooling**
```env
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=40
```

---

## Debugging Tips

### Enable Debug Logging

```env
DEBUG=true
LOG_LEVEL=DEBUG
CREW_VERBOSE=true
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api

# Last 100 lines
docker-compose logs --tail=100 api

# Follow logs with grep
docker-compose logs -f api | grep ERROR
```

### Database Debugging

```bash
# Connect to PostgreSQL
docker exec -it opsorchestrion-postgres psql -U postgres -d opsorchestrion

# Check recent events
SELECT event_id, event_type, status, created_at 
FROM events 
ORDER BY created_at DESC 
LIMIT 10;

# Check stuck events
SELECT * FROM events 
WHERE status IN ('analyzing', 'executing') 
AND created_at < NOW() - INTERVAL '1 hour';
```

### Redis Debugging

```bash
# Connect to Redis
docker exec -it opsorchestrion-redis redis-cli

# Check keys
KEYS *

# Get specific key
GET event:evt_abc123:status

# Monitor commands
MONITOR
```

### API Debugging

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test event creation
curl -X POST http://localhost:8000/api/v1/events \
  -H 'Content-Type: application/json' \
  -d '{
    "event_type": "ci_failure",
    "source": "jenkins",
    "environment": "staging",
    "error_message": "Test error"
  }'

# Check metrics
curl http://localhost:8000/metrics
```

### Python Debugging

```python
# Add breakpoint in code
import pdb; pdb.set_trace()

# Or use ipdb for better interface
import ipdb; ipdb.set_trace()

# Run with debugger
python -m pdb -m uvicorn opsorchestrion.api.main:app
```

---

## Getting Help

### Check Documentation
- [Installation Guide](installation.md)
- [Configuration Reference](configuration.md)
- [Architecture Deep Dive](architecture.md)

### Community Support
- [GitHub Issues](https://github.com/jaysingh8103/opsorchestrion/issues)
- [GitHub Discussions](https://github.com/jaysingh8103/opsorchestrion/discussions)

### Collect Debug Information

```bash
# Generate debug report
./scripts/debug_report.sh

# Includes:
# - Docker container status
# - Service logs (last 1000 lines)
# - Environment variables (sanitized)
# - Database connection test
# - API health check
# - System resources
```

---

**Next Steps:**
- [Monitoring & Observability](monitoring.md)
- [Backup & Recovery](backup.md)
- [Performance Tuning](../README.md#performance-metrics)
