# Installation Guide

## Table of Contents
- [Prerequisites](#prerequisites)
- [Quick Installation](#quick-installation)
- [Detailed Installation](#detailed-installation)
- [Platform-Specific Instructions](#platform-specific-instructions)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

### System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **CPU** | 2 cores | 4+ cores |
| **RAM** | 4 GB | 8+ GB |
| **Disk** | 20 GB | 50+ GB SSD |
| **OS** | Linux, macOS | Ubuntu 22.04 LTS |

### Required Software

- **Docker** 20.10+ and Docker Compose 2.0+
- **Python** 3.11 or higher
- **Git** 2.30+
- **OpenAI API Key** (for GPT-4 access)

### Optional Dependencies

- **Kubernetes** 1.24+ (for production deployment)
- **Terraform** 1.5+ (for infrastructure management)
- **kubectl** (for Kubernetes operations)

---

## Quick Installation

Get up and running in **10 minutes**:

```bash
# 1. Clone the repository
git clone https://github.com/jaysingh8103/opsorchestrion.git
cd opsorchestrion

# 2. Configure environment
cp .env.example .env
# Edit .env with your OpenAI API key
nano .env  # or use your preferred editor

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Start all services with Docker Compose
docker-compose up -d

# 5. Verify installation
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "services": {
    "api": "running",
    "database": "connected",
    "redis": "connected"
  }
}
```

---

## Detailed Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/jaysingh8103/opsorchestrion.git
cd opsorchestrion
```

### Step 2: Environment Configuration

```bash
cp .env.example .env
```

**Edit `.env` file with required values:**

```env
# REQUIRED: OpenAI API Key
OPENAI_API_KEY=sk-your-actual-openai-api-key-here

# REQUIRED: API Secret Key (generate a secure random string)
API_SECRET_KEY=$(openssl rand -hex 32)

# OPTIONAL: Adjust risk thresholds
RISK_AUTO_EXECUTE_THRESHOLD=30
RISK_REQUIRE_APPROVAL_THRESHOLD=70
RISK_BLOCK_THRESHOLD=90

# OPTIONAL: Slack notifications
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

### Step 3: Install Python Dependencies

**Using pip:**
```bash
pip install -r requirements.txt
```

**Using Poetry (recommended for development):**
```bash
poetry install
poetry shell
```

### Step 4: Database Setup

**Option A: Using Docker Compose (Recommended)**
```bash
docker-compose up -d postgres redis
```

**Option B: Manual PostgreSQL Setup**
```bash
# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# Create database
sudo -u postgres createdb opsorchestrion
sudo -u postgres createuser opsorchestrion_user

# Set password
sudo -u postgres psql
ALTER USER opsorchestrion_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE opsorchestrion TO opsorchestrion_user;
\q

# Update .env
DATABASE_URL=postgresql://opsorchestrion_user:your_password@localhost:5432/opsorchestrion
```

### Step 5: Start Services

**Full Stack with Docker Compose:**
```bash
docker-compose up -d
```

**Individual Services:**
```bash
# API only (for development)
export PYTHONPATH=$PWD/src
python -m uvicorn opsorchestrion.api.main:app --reload --host 0.0.0.0 --port 8000

# n8n workflows
docker-compose up -d n8n

# Monitoring stack
docker-compose up -d prometheus grafana
```

### Step 6: Initialize Database Schema

```bash
# Run migrations (if using Alembic)
alembic upgrade head

# Or use initialization script
python scripts/init_db.py
```

### Step 7: Import n8n Workflows

```bash
# Access n8n UI
open http://localhost:5678

# Login with credentials (from .env)
# Username: admin
# Password: admin

# Import workflows from n8n/workflows/ directory
# - Click "Workflows" → "Import from File"
# - Select workflow JSON files
# - Activate each workflow
```

---

## Platform-Specific Instructions

### Ubuntu/Debian

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo apt-get install docker-compose-plugin

# Install Python 3.11
sudo apt-get install python3.11 python3.11-venv python3-pip

# Clone and setup
git clone https://github.com/jaysingh8103/opsorchestrion.git
cd opsorchestrion
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### macOS

```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Docker Desktop
brew install --cask docker

# Install Python 3.11
brew install python@3.11

# Clone and setup
git clone https://github.com/jaysingh8103/opsorchestrion.git
cd opsorchestrion
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Windows (WSL2)

```powershell
# Install WSL2
wsl --install -d Ubuntu-22.04

# Launch WSL2 and follow Ubuntu instructions above
wsl

# Inside WSL2:
git clone https://github.com/jaysingh8103/opsorchestrion.git
cd opsorchestrion
# ... continue with Ubuntu instructions
```

---

## Verification

### 1. Check Service Health

```bash
# API health check
curl http://localhost:8000/health

# Check all containers
docker-compose ps

# Expected output: all services "Up"
```

### 2. Access Web Interfaces

| Service | URL | Credentials |
|---------|-----|-------------|
| **API Documentation** | http://localhost:8000/docs | None |
| **n8n Workflows** | http://localhost:5678 | admin / admin |
| **Grafana Dashboards** | http://localhost:3000 | admin / admin |
| **Prometheus Metrics** | http://localhost:9090 | None |

### 3. Test Event Processing

```bash
# Trigger a test CI failure event
python examples/trigger_ci_failure.py

# Check logs
docker-compose logs -f api

# Expected: Event processed successfully
```

### 4. Verify Database Connection

```bash
# Connect to PostgreSQL
docker exec -it opsorchestrion-postgres psql -U postgres -d opsorchestrion

# Check tables
\dt

# Expected tables: events, incidents, memory_store, etc.
\q
```

### 5. Check Metrics

```bash
# Prometheus metrics endpoint
curl http://localhost:8000/metrics | grep opsorchestrion

# Expected: Various metrics exposed
```

---

## Troubleshooting

### Issue: Port Already in Use

**Error:**
```
Error starting userland proxy: listen tcp4 0.0.0.0:8000: bind: address already in use
```

**Solution:**
```bash
# Find process using port
sudo lsof -i :8000

# Kill process or change port in docker-compose.yml
ports:
  - "8001:8000"  # Use different host port
```

### Issue: OpenAI API Key Invalid

**Error:**
```
AuthenticationError: Incorrect API key provided
```

**Solution:**
```bash
# Verify API key in .env
cat .env | grep OPENAI_API_KEY

# Test API key
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# Get new key from https://platform.openai.com/api-keys
```

### Issue: Database Connection Failed

**Error:**
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solution:**
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres

# Verify DATABASE_URL in .env
echo $DATABASE_URL
```

### Issue: Docker Compose Version Mismatch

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

# Or use docker compose (without hyphen)
docker compose up -d
```

### Issue: Permission Denied

**Error:**
```
Got permission denied while trying to connect to the Docker daemon socket
```

**Solution:**
```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Logout and login again, or run:
newgrp docker

# Test
docker ps
```

---

## Next Steps

After successful installation:

1. **Configure Integrations** - See [configuration.md](configuration.md)
2. **Set Up Monitoring** - See [monitoring.md](monitoring.md)
3. **Deploy to Production** - See [deployment.md](deployment.md)
4. **Create Custom Flows** - See [custom_flows.md](custom_flows.md)

---

**Need Help?**
- [Troubleshooting Guide](troubleshooting.md)
- [GitHub Issues](https://github.com/jaysingh8103/opsorchestrion/issues)
- [Community Discussions](https://github.com/jaysingh8103/opsorchestrion/discussions)
