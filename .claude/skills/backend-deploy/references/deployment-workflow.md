# Deployment Workflow

Complete reference for deploying FortiFlow backend to production VPS.

## Architecture

- **VPS**: 72.61.166.22
- **Stack**: Docker Compose (PostgreSQL + FastAPI + Nginx)
- **Method**: rsync + Docker rebuild
- **Database**: PostgreSQL in Docker container

## Standard Deployment Flow

### 1. Pre-deployment

```bash
cd backend

# Ensure tests pass
source venv/bin/activate
pytest -v

# Review changes
git status
git log --oneline -5
```

### 2. Run Deployment Script

```bash
cd backend
.claude/skills/backend-deploy/scripts/deploy.sh
```

The script automatically:
1. ✓ Checks prerequisites (SSH, .env, main.py)
2. ✓ Runs tests
3. ✓ Backs up database
4. ✓ Syncs code to VPS via rsync
5. ✓ Rebuilds Docker backend image
6. ✓ Restarts containers
7. ✓ Runs migrations
8. ✓ Validates health

### 3. Post-deployment Verification

```bash
# Run health checks
.claude/skills/backend-deploy/scripts/health-check.sh

# Manually verify critical endpoints
curl http://72.61.166.22/health
curl http://72.61.166.22/docs

# Check logs
ssh root@72.61.166.22 "docker logs --tail 50 fortiflow_backend"
```

## Rollback Procedure

If deployment fails or introduces issues:

```bash
# List available backups
.claude/skills/backend-deploy/scripts/rollback.sh

# Rollback to specific backup
.claude/skills/backend-deploy/scripts/rollback.sh backup_20240115_143022.sql
```

## Manual Deployment Steps

If automated script fails, deploy manually:

```bash
# 1. Backup database
ssh root@72.61.166.22
cd /opt/fortiflow/backend
docker exec fortiflow_postgres pg_dump -U fortiflow fortiflow > backups/manual_backup_$(date +%Y%m%d_%H%M%S).sql

# 2. Sync code from local machine
rsync -avz --delete \
  --exclude 'venv/' \
  --exclude '__pycache__/' \
  --exclude '*.pyc' \
  backend/ root@72.61.166.22:/opt/fortiflow/backend/

# 3. On VPS, rebuild and restart
ssh root@72.61.166.22
cd /opt/fortiflow/backend
docker-compose build backend
docker-compose down backend
docker-compose up -d backend

# 4. Run migrations
docker exec fortiflow_backend python scripts/migrate_add_subscriptions.py

# 5. Verify
curl http://72.61.166.22/health
docker logs --tail 50 fortiflow_backend
```

## Environment Variables

Required in `/opt/fortiflow/backend/.env` on VPS:

```bash
# Database
DATABASE_URL=postgresql://fortiflow:PASSWORD@postgres:5432/fortiflow

# JWT
SECRET_KEY=<generate with: openssl rand -hex 32>

# Email (SendGrid)
USE_REAL_EMAIL=true
SENDGRID_API_KEY=SG.xxx
FROM_EMAIL=noreply@fortiflow.com

# Frontend URL for emails
FRONTEND_URL=https://fortiflow.com

# Stripe
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_PUBLISHABLE_KEY=pk_live_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
STRIPE_PRICE_ID=price_xxx
```

## Database Migrations

Migrations run automatically during deployment. To run manually:

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend

# List migration scripts
ls scripts/migrate_*.py

# Run specific migration
docker exec fortiflow_backend python scripts/migrate_add_subscriptions.py
```

## Monitoring

### Health Endpoint

```bash
curl http://72.61.166.22/health
```

Expected response:
```json
{"status": "healthy"}
```

### Docker Logs

```bash
# Real-time logs
ssh root@72.61.166.22 "docker logs -f fortiflow_backend"

# Last 100 lines
ssh root@72.61.166.22 "docker logs --tail 100 fortiflow_backend"

# Search for errors
ssh root@72.61.166.22 "docker logs --tail 500 fortiflow_backend | grep -i error"
```

### Container Status

```bash
ssh root@72.61.166.22 "docker ps"
```

All containers should show "Up" status:
- `fortiflow_backend`
- `fortiflow_postgres`
- `fortiflow_nginx`

## Backup Management

### Create Manual Backup

```bash
.claude/skills/backend-deploy/scripts/backup-db.sh backup
```

### List Backups

```bash
.claude/skills/backend-deploy/scripts/backup-db.sh list
```

### Download Backup Locally

```bash
.claude/skills/backend-deploy/scripts/backup-db.sh download backup_20240115_143022.sql
```

Backups are stored in `/opt/fortiflow/backend/backups/` on VPS.

## Performance Monitoring

### Check Resource Usage

```bash
ssh root@72.61.166.22 "docker stats --no-stream"
```

### Database Size

```bash
ssh root@72.61.166.22 "docker exec fortiflow_postgres psql -U fortiflow -c 'SELECT pg_size_pretty(pg_database_size(current_database()));'"
```

## Security Notes

- SSH key authentication recommended over passwords
- `.env` file contains sensitive credentials - never commit
- Database backups contain user data - handle securely
- Always test Stripe webhooks after deployment
- Review Docker logs for authentication failures
