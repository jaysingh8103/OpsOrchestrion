# Deployment Guide

## Prerequisites

- Docker and Docker Compose installed
- OpenAI API key for CrewAI agents
- (Optional) Slack webhook for notifications
- (Optional) Jenkins/GitHub access tokens

## Environment Setup

1. **Copy environment template**
```bash
cp .env.example .env
```

2. **Configure required variables**

Edit `.env` and set:

```env
# Required
OPENAI_API_KEY=sk-your-openai-key
API_SECRET_KEY=your-random-secret-key-min-32-chars

# Optional but recommended
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
JENKINS_URL=http://your-jenkins-url
JENKINS_TOKEN=your-jenkins-token
GITHUB_TOKEN=your-github-token
```

## Deployment Options

### Option 1: Docker Compose (Recommended)

**Start all services:**
```bash
docker-compose up -d
```

**Check status:**
```bash
docker-compose ps
```

**View logs:**
```bash
docker-compose logs -f api
```

**Stop services:**
```bash
docker-compose down
```

### Option 2: Kubernetes

Coming soon - Kubernetes manifests in `k8s/` directory.

### Option 3: Manual Deployment

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up database:**
```bash
# Start PostgreSQL
# Start Redis
```

3. **Run migrations:**
```bash
alembic upgrade head
```

4. **Start API:**
```bash
uvicorn opsorchestrion.api.main:app --host 0.0.0.0 --port 8000
```

## Post-Deployment

### 1. Import n8n Workflows

1. Access n8n at `http://localhost:5678`
2. Login with credentials (default: admin/admin)
3. Import workflows from `n8n/workflows/`

### 2. Configure Webhooks

Update your CI/CD systems to send events to:
```
http://your-domain:8000/api/v1/events
```

### 3. Set Up Monitoring

Access Grafana at `http://localhost:3000` and import dashboards.

## Production Considerations

### Security

- [ ] Change default passwords
- [ ] Enable HTTPS/TLS
- [ ] Configure API authentication
- [ ] Set up firewall rules
- [ ] Enable audit logging

### Scaling

- [ ] Use external PostgreSQL (RDS, Cloud SQL)
- [ ] Use external Redis (ElastiCache, Cloud Memorystore)
- [ ] Scale API horizontally with load balancer
- [ ] Configure resource limits

### Monitoring

- [ ] Set up alerts in Prometheus
- [ ] Configure log aggregation
- [ ] Enable distributed tracing
- [ ] Monitor API performance

## Troubleshooting

### API won't start

Check logs:
```bash
docker-compose logs api
```

Common issues:
- Missing environment variables
- Database connection failed
- Redis connection failed

### Events not processing

1. Check API health: `curl http://localhost:8000/health`
2. Check event logs in database
3. Verify n8n workflow is active
4. Check CrewAI agent logs

### High memory usage

- Reduce `DATABASE_POOL_SIZE`
- Increase `REDIS_TTL` to reduce cache size
- Scale horizontally instead of vertically
