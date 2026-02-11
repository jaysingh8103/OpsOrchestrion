# 🚀 Quick Start Guide

Get OpsOrchestrion up and running in **10 minutes**.

## Prerequisites

Before you begin, ensure you have:

- **Python 3.11+** installed ([Download](https://www.python.org/downloads/))
- **Docker & Docker Compose** installed ([Download](https://www.docker.com/get-started))
- **OpenAI API Key** for CrewAI agents ([Get API Key](https://platform.openai.com/api-keys))
- **Git** for cloning the repository

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/jaysingh8103/opsorchestrion.git
cd opsorchestrion
```

### 2. Set Up Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your configuration
# Windows: notepad .env
# Linux/Mac: nano .env
```

**Required Environment Variables:**

```env
# OpenAI Configuration (Required)
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-4

# API Configuration (Required)
API_SECRET_KEY=your-secret-key-min-32-characters-long

# Database Configuration (Required)
DATABASE_URL=postgresql://opsorch:opsorch@postgres:5432/opsorchestrion

# n8n Configuration (Required)
N8N_WEBHOOK_URL=http://n8n:5678/webhook
N8N_API_KEY=your-n8n-api-key
N8N_BASE_URL=http://n8n:5678
```

> **💡 Tip**: Generate a secure API secret key with:
> ```bash
> python -c "import secrets; print(secrets.token_urlsafe(32))"
> ```

### 3. Install Python Dependencies

```bash
# Using pip (recommended for production)
pip install -r requirements.txt

# OR using Poetry (recommended for development)
poetry install

# Verify installation
python -c "import pydantic_settings; print('✓ Dependencies installed successfully')"
```

> **⚠️ Troubleshooting**: If you encounter `ModuleNotFoundError: No module named 'pydantic_settings'`:
> ```bash
> pip install pydantic-settings>=2.6.0
> ```
> Note: `pydantic-settings` is a separate package from `pydantic`.

### 4. Start Services with Docker Compose

```bash
# Start all services in detached mode
docker-compose up -d

# Check service status
docker-compose ps
```

**Services Started:**

| Service | URL | Credentials |
|---------|-----|-------------|
| **OpsOrchestrion API** | http://localhost:8000 | N/A |
| **API Documentation** | http://localhost:8000/docs | N/A |
| **n8n Workflow Engine** | http://localhost:5678 | admin / admin |
| **PostgreSQL Database** | localhost:5432 | opsorch / opsorch |
| **Redis Cache** | localhost:6379 | N/A |
| **Prometheus Metrics** | http://localhost:9090 | N/A |
| **Grafana Dashboards** | http://localhost:3000 | admin / admin |

### 5. Verify Installation

```bash
# Check API health
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","version":"0.1.0","timestamp":"2026-02-11T21:46:39Z"}
```

**Verify all services are running:**

```bash
# View logs
docker-compose logs -f api

# Check specific service
docker-compose logs n8n
```

## First Run - Send a Test Event

### Example: CI Failure Event

Send a test CI failure event to trigger the platform:

```bash
curl -X POST http://localhost:8000/api/v1/events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "ci_failure",
    "source": "jenkins",
    "repo": "backend-service",
    "environment": "staging",
    "logs": "ModuleNotFoundError: No module named '\''requests'\''",
    "error_message": "Build failed due to missing dependency"
  }'
```

**Expected Response:**

```json
{
  "event_id": "evt_abc123",
  "status": "processing",
  "flow_started": true,
  "message": "CI failure event received and processing started"
}
```

### What Happens Next?

1. ✅ **Event Received** - API validates and routes the event
2. 🔍 **AI Analysis** - CrewAI agent analyzes logs and identifies root cause
3. ⚖️ **Risk Assessment** - Policy engine evaluates severity and determines action
4. 🔧 **Remediation** - If low risk: auto-execute fix; if high risk: request approval
5. ✅ **Verification** - Verify resolution and update memory store
6. 📊 **Notification** - Send results via Slack/n8n

### Monitor Event Processing

```bash
# View API logs
docker-compose logs -f api

# View agent activity
docker-compose logs -f api | grep "CrewAI"

# Check Prometheus metrics
curl http://localhost:8000/metrics | grep opsorchestrion
```

## Configure n8n Workflows

### 1. Access n8n

Open http://localhost:5678 and login with:
- **Username**: admin
- **Password**: admin

### 2. Import Workflow

1. Click **Workflows** → **Import from File**
2. Select `n8n/workflows/ci_failure_workflow.json`
3. Click **Save**

### 3. Configure Webhook URLs

Update the webhook nodes to point to your OpsOrchestrion API:

```
http://api:8000/api/v1/events
http://api:8000/api/v1/approvals
```

### 4. Activate Workflow

Click the **Active** toggle to enable the workflow.

## Development Mode

Run the API locally without Docker for development:

```bash
# Set PYTHONPATH (Linux/Mac)
export PYTHONPATH=$PWD/src

# Set PYTHONPATH (Windows CMD)
set PYTHONPATH=%CD%\src

# Set PYTHONPATH (Windows PowerShell)
$env:PYTHONPATH="$PWD\src"

# Run API with hot reload
python -m uvicorn opsorchestrion.api.main:app --reload --host 0.0.0.0 --port 8000
```

**Run Tests:**

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=opsorchestrion --cov-report=html

# Run specific test file
pytest tests/test_risk_policy.py -v
```

## Common Issues & Solutions

### Issue: `pydantic_settings` Import Error

**Error:**
```
ModuleNotFoundError: No module named 'pydantic_settings'
```

**Solution:**
```bash
pip install pydantic-settings>=2.6.0
```

### Issue: Docker Compose Fails to Start

**Error:**
```
ERROR: Port 8000 is already in use
```

**Solution:**
```bash
# Find and stop the process using port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -ti:8000 | xargs kill -9
```

### Issue: Database Connection Failed

**Error:**
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solution:**
```bash
# Restart PostgreSQL container
docker-compose restart postgres

# Check PostgreSQL logs
docker-compose logs postgres

# Verify DATABASE_URL in .env matches docker-compose.yml
```

### Issue: OpenAI API Rate Limit

**Error:**
```
openai.error.RateLimitError: Rate limit exceeded
```

**Solution:**
- Check your OpenAI API quota and billing
- Reduce `CREW_VERBOSE` in `.env` to minimize API calls
- Consider using `gpt-3.5-turbo` instead of `gpt-4` for development

## Next Steps

Now that OpsOrchestrion is running:

1. **Explore the API** - Visit http://localhost:8000/docs for interactive API documentation
2. **Configure Risk Policies** - Edit risk thresholds in `.env` to match your requirements
3. **Set Up Integrations** - Connect Jenkins, GitHub, Slack, and other tools
4. **Create Custom Flows** - Build your own orchestration flows for specific use cases
5. **Monitor Metrics** - Set up Grafana dashboards for platform observability

## Additional Resources

- [Main Documentation](README.md) - Complete platform overview
- [Architecture Guide](docs/architecture.md) - Deep dive into system design
- [Configuration Reference](docs/configuration.md) - All environment variables explained
- [API Reference](http://localhost:8000/docs) - Interactive API documentation
- [Contributing Guide](CONTRIBUTING.md) - How to contribute to the project

## Getting Help

- **GitHub Issues** - Report bugs or request features
- **GitHub Discussions** - Ask questions and share ideas
- **Slack Community** - Join for real-time support
- **Documentation** - Check the `docs/` folder for detailed guides

---

**Ready to deploy to production?** Check out the [Deployment Guide](docs/deployment.md) for Kubernetes, cloud platforms, and high-availability configurations.
