# Backup & Recovery

## Table of Contents
- [Backup Strategy](#backup-strategy)
- [Database Backups](#database-backups)
- [Configuration Backups](#configuration-backups)
- [Recovery Procedures](#recovery-procedures)
- [Disaster Recovery](#disaster-recovery)

---

## Backup Strategy

### What to Backup

| Component | Frequency | Retention | Priority |
|-----------|-----------|-----------|----------|
| **PostgreSQL Database** | Hourly | 30 days | Critical |
| **Redis Data** | Daily | 7 days | High |
| **Configuration Files** | On change | 90 days | High |
| **n8n Workflows** | On change | 90 days | Medium |
| **Application Logs** | Daily | 30 days | Medium |

---

## Database Backups

### PostgreSQL Automated Backups

```bash
#!/bin/bash
# scripts/backup_postgres.sh

BACKUP_DIR="/backups/postgres"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/opsorchestrion_$TIMESTAMP.sql.gz"

# Create backup
docker exec opsorchestrion-postgres pg_dump \
  -U postgres \
  -d opsorchestrion \
  | gzip > "$BACKUP_FILE"

# Keep only last 30 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete

echo "Backup completed: $BACKUP_FILE"
```

### Schedule with Cron

```bash
# Add to crontab
crontab -e

# Hourly backups
0 * * * * /path/to/scripts/backup_postgres.sh

# Daily full backup
0 2 * * * /path/to/scripts/backup_postgres_full.sh
```

### Restore PostgreSQL

```bash
# Stop API service
docker-compose stop api

# Restore from backup
gunzip < /backups/postgres/opsorchestrion_20260211_020000.sql.gz \
  | docker exec -i opsorchestrion-postgres psql -U postgres -d opsorchestrion

# Restart services
docker-compose start api
```

---

## Configuration Backups

### Backup Configuration Files

```bash
#!/bin/bash
# scripts/backup_config.sh

BACKUP_DIR="/backups/config"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create backup archive
tar -czf "$BACKUP_DIR/config_$TIMESTAMP.tar.gz" \
  .env \
  config/ \
  n8n/workflows/ \
  monitoring/prometheus.yml

echo "Configuration backup completed"
```

### Version Control for Configs

```bash
# Initialize git repo for configs
cd config/
git init
git add .
git commit -m "Initial configuration"

# Push to remote
git remote add origin git@github.com:yourorg/opsorchestrion-config.git
git push -u origin main
```

---

## Recovery Procedures

### Full System Recovery

```bash
# 1. Clone repository
git clone https://github.com/jaysingh8103/opsorchestrion.git
cd opsorchestrion

# 2. Restore configuration
tar -xzf /backups/config/config_latest.tar.gz

# 3. Start services
docker-compose up -d postgres redis

# 4. Restore database
gunzip < /backups/postgres/latest.sql.gz \
  | docker exec -i opsorchestrion-postgres psql -U postgres -d opsorchestrion

# 5. Start remaining services
docker-compose up -d

# 6. Verify
curl http://localhost:8000/health
```

---

## Disaster Recovery

### RTO & RPO Targets

- **RTO (Recovery Time Objective)**: 1 hour
- **RPO (Recovery Point Objective)**: 1 hour

### DR Checklist

- [ ] Database backups stored off-site (S3, GCS)
- [ ] Configuration in version control
- [ ] Documented recovery procedures
- [ ] Regular DR drills (quarterly)
- [ ] Monitoring and alerting configured

---

**Next Steps:**
- [Monitoring & Observability](monitoring.md)
- [Deployment Guide](deployment.md)
