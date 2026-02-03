---
name: backend-deploy
description: Deploy FortiFlow FastAPI backend to production VPS (72.61.166.22) using Docker Compose. Use when deploying backend changes, updating production, performing rollbacks, checking deployment health, managing database backups, or troubleshooting deployment issues. Handles rsync code sync, Docker rebuild, database migrations, health checks, and automated rollback on failure.
---

# Backend Deployment

Deploy FortiFlow backend to production VPS with automated testing, backup, and health verification.

## Quick Start

### Deploy to Production

```bash
cd backend
.claude/skills/backend-deploy/scripts/deploy.sh
```

The script automatically handles:
- Pre-deployment tests
- Database backup
- Code sync via rsync
- Docker rebuild
- Migrations
- Health checks

### Check Deployment Health

```bash
.claude/skills/backend-deploy/scripts/health-check.sh
```

### Rollback to Previous Version

```bash
# List available backups
.claude/skills/backend-deploy/scripts/rollback.sh

# Rollback to specific backup
.claude/skills/backend-deploy/scripts/rollback.sh backup_20240115_143022.sql
```

## Available Scripts

All scripts located in `scripts/`:

- **deploy.sh** - Full deployment workflow (tests → backup → sync → rebuild → verify)
- **health-check.sh** - Comprehensive health verification (containers, endpoints, logs)
- **rollback.sh** - Restore database from backup and restart services
- **backup-db.sh** - Manual database backup/download (auto-runs during deploy)

## Environment Setup

### VPS Configuration

Production environment variables must exist in `/opt/fortiflow/backend/.env` on VPS.

Use `assets/.env.production.template` as reference for required variables:
- Database credentials (PostgreSQL)
- JWT SECRET_KEY
- SendGrid email configuration
- Stripe live API keys
- Frontend URL for redirects

### SSH Access

Scripts require SSH access to VPS:

```bash
# Test connection
ssh root@72.61.166.22 "echo 'SSH OK'"

# Optional: Configure SSH key
ssh-copy-id root@72.61.166.22
```

Set `VPS_USER` environment variable if using non-root user:
```bash
export VPS_USER=fortiflow
```

## Deployment Architecture

- **VPS**: 72.61.166.22
- **Method**: rsync + Docker Compose rebuild
- **Stack**: PostgreSQL + FastAPI + Nginx (all in Docker)
- **Backups**: Automatic before each deployment (keeps last 10)
- **Migrations**: Auto-run after container restart

## Detailed Workflows

For comprehensive deployment procedures, VPS setup, and troubleshooting:

- **Deployment workflow** - See [references/deployment-workflow.md](references/deployment-workflow.md) for detailed deployment steps, manual procedures, monitoring, and backup management
- **VPS setup** - See [references/vps-setup.md](references/vps-setup.md) for initial VPS configuration, Docker setup, SSH keys, firewall, SSL, Stripe webhooks, and automated backups
- **Troubleshooting** - See [references/troubleshooting.md](references/troubleshooting.md) for common issues, error solutions, and emergency procedures

## Common Tasks

### Deploy after Code Changes

```bash
cd backend
git pull  # Get latest changes
.claude/skills/backend-deploy/scripts/deploy.sh
```

### Deploy with Migrations

Migrations run automatically during deployment. To run manually:

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend
docker exec fortiflow_backend python scripts/migrate_add_subscriptions.py
```

### Verify Production Status

```bash
# Quick health check
curl http://72.61.166.22/health

# Full health verification
.claude/skills/backend-deploy/scripts/health-check.sh

# View recent logs
ssh root@72.61.166.22 "docker logs --tail 50 fortiflow_backend"
```

### Manual Backup Before Risky Changes

```bash
.claude/skills/backend-deploy/scripts/backup-db.sh backup
```

### Download Backup Locally

```bash
# List backups
.claude/skills/backend-deploy/scripts/backup-db.sh list

# Download specific backup
.claude/skills/backend-deploy/scripts/backup-db.sh download backup_20240115_143022.sql
```

## Pre-deployment Checklist

Before running deploy.sh, ensure:

1. ✓ Backend tests pass locally (`pytest`)
2. ✓ `.env` file exists in backend directory
3. ✓ SSH access to VPS works
4. ✓ No critical errors in current production logs
5. ✓ Migrations tested on local SQLite database if applicable

## Post-deployment Verification

After successful deployment:

1. ✓ Health endpoint responds: `curl http://72.61.166.22/health`
2. ✓ API docs accessible: `curl http://72.61.166.22/docs`
3. ✓ Test critical endpoints (auth, subscriptions)
4. ✓ Review logs for errors: `ssh root@72.61.166.22 "docker logs --tail 50 fortiflow_backend"`
5. ✓ Verify Stripe webhooks if subscription changes

## Deployment Failures

If deployment fails:

1. **Check health-check.sh output** - Identifies specific failure point
2. **Review logs** - `ssh root@72.61.166.22 "docker logs fortiflow_backend"`
3. **Rollback if needed** - Use most recent backup
4. **Consult troubleshooting.md** - See [references/troubleshooting.md](references/troubleshooting.md)

Deploy script automatically creates backup before changes, enabling safe rollback.

## Security Notes

- Never commit `.env` with production credentials
- Use SSH key authentication (not passwords)
- Keep Stripe webhook secret secure
- Rotate SECRET_KEY periodically (requires user re-login)
- Review Docker logs for authentication failures after deployment
- Verify Stripe is in live mode for production

## Performance Monitoring

Monitor VPS resources after deployment:

```bash
# Container resource usage
ssh root@72.61.166.22 "docker stats --no-stream"

# Database size
ssh root@72.61.166.22 "docker exec fortiflow_postgres psql -U fortiflow -c 'SELECT pg_size_pretty(pg_database_size(current_database()));'"

# Disk space
ssh root@72.61.166.22 "df -h"
```
