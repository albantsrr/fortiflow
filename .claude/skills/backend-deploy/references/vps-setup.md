# VPS Setup Guide

Complete setup guide for FortiFlow backend production VPS (72.61.166.22).

## Initial VPS Setup

### 1. Install Docker & Docker Compose

```bash
# Update system
apt-get update && apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
apt-get install docker-compose-plugin -y

# Verify installation
docker --version
docker compose version
```

### 2. Create Application Directory

```bash
mkdir -p /opt/fortiflow/backend
cd /opt/fortiflow/backend
```

### 3. Setup Environment Variables

```bash
cd /opt/fortiflow/backend

# Copy template (will be synced from local via rsync)
cp .env.example .env

# Edit with actual credentials
nano .env
```

Required variables:
```bash
# Database
POSTGRES_USER=fortiflow
POSTGRES_PASSWORD=<generate-strong-password>
POSTGRES_DB=fortiflow
DATABASE_URL=postgresql://fortiflow:<password>@postgres:5432/fortiflow

# JWT
SECRET_KEY=<openssl rand -hex 32>

# Email
USE_REAL_EMAIL=true
SENDGRID_API_KEY=<from-sendgrid-dashboard>
FROM_EMAIL=noreply@fortiflow.com

# Frontend URL
FRONTEND_URL=https://fortiflow.com

# Stripe (use live keys for production)
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_PUBLISHABLE_KEY=pk_live_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
STRIPE_PRICE_ID=price_xxx
```

### 4. Initial Code Deployment

From local machine:

```bash
cd /path/to/fortiflow/backend
rsync -avz --exclude 'venv/' --exclude '__pycache__/' . root@72.61.166.22:/opt/fortiflow/backend/
```

### 5. Start Services

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend

# Start all services
docker-compose up -d

# Verify containers are running
docker ps

# Check logs
docker logs fortiflow_backend
docker logs fortiflow_postgres
docker logs fortiflow_nginx
```

### 6. Initialize Database

```bash
# Database tables are created automatically by SQLAlchemy
# Verify database connection
docker exec fortiflow_postgres psql -U fortiflow -c '\l'
docker exec fortiflow_postgres psql -U fortiflow -d fortiflow -c '\dt'
```

### 7. Test Endpoints

```bash
curl http://72.61.166.22/health
curl http://72.61.166.22/docs
```

## SSH Configuration

### Setup Key-based Authentication

On local machine:

```bash
# Generate SSH key (if not exists)
ssh-keygen -t ed25519 -C "fortiflow-deploy"

# Copy to VPS
ssh-copy-id root@72.61.166.22

# Test connection
ssh root@72.61.166.22 "echo 'SSH OK'"
```

### Optional: Configure SSH Config

Edit `~/.ssh/config`:

```
Host fortiflow-vps
    HostName 72.61.166.22
    User root
    IdentityFile ~/.ssh/id_ed25519
```

Now connect with: `ssh fortiflow-vps`

## Firewall Configuration

```bash
# Allow SSH (port 22)
ufw allow 22/tcp

# Allow HTTP (port 80)
ufw allow 80/tcp

# Allow HTTPS (port 443) if using SSL
ufw allow 443/tcp

# Enable firewall
ufw enable

# Check status
ufw status
```

## Docker Configuration

### Resource Limits

Edit `docker-compose.yml` to add resource limits:

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 1G
        reservations:
          cpus: '1'
          memory: 512M
```

### Logging Configuration

Configure Docker logging to prevent disk fill:

```bash
# Edit /etc/docker/daemon.json
cat > /etc/docker/daemon.json << 'EOF'
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

# Restart Docker
systemctl restart docker
```

## Nginx Configuration

If using domain name, configure Nginx:

```bash
cd /opt/fortiflow/backend/nginx

# Edit nginx.conf
nano nginx.conf
```

Add domain name:

```nginx
server {
    listen 80;
    server_name fortiflow.com www.fortiflow.com;
    # ... rest of config
}
```

## SSL/HTTPS Setup (Optional)

Using Let's Encrypt:

```bash
# Install certbot
apt-get install certbot python3-certbot-nginx -y

# Obtain certificate
certbot --nginx -d fortiflow.com -d www.fortiflow.com

# Auto-renewal is configured automatically
# Test renewal
certbot renew --dry-run
```

## Monitoring Setup

### Install monitoring tools

```bash
apt-get install htop iotop nethogs -y
```

### Setup log rotation

```bash
cat > /etc/logrotate.d/fortiflow << 'EOF'
/opt/fortiflow/backend/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
EOF
```

## Backup Configuration

### Automated Daily Backups

Create cron job for daily backups:

```bash
crontab -e
```

Add:

```cron
# Daily database backup at 3 AM
0 3 * * * cd /opt/fortiflow/backend && docker exec fortiflow_postgres pg_dump -U fortiflow fortiflow > backups/auto_backup_$(date +\%Y\%m\%d).sql

# Weekly cleanup of old backups (keep 30 days)
0 4 * * 0 find /opt/fortiflow/backend/backups -name "auto_backup_*.sql" -mtime +30 -delete
```

## Stripe Webhook Configuration

### Setup Webhook Endpoint

1. Go to Stripe Dashboard → Developers → Webhooks
2. Add endpoint: `http://72.61.166.22/api/subscriptions/webhook`
3. Select events:
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`
4. Copy webhook secret to `.env` as `STRIPE_WEBHOOK_SECRET`

### Test Webhook

```bash
# Stripe CLI for testing
stripe listen --forward-to http://72.61.166.22/api/subscriptions/webhook
```

## Maintenance Tasks

### Update Docker Images

```bash
cd /opt/fortiflow/backend
docker-compose pull
docker-compose up -d
```

### Clean Docker System

```bash
# Remove unused images/containers
docker system prune -a

# Check disk usage
docker system df
```

### Database Maintenance

```bash
# Vacuum database
docker exec fortiflow_postgres psql -U fortiflow -d fortiflow -c 'VACUUM ANALYZE;'

# Check database size
docker exec fortiflow_postgres psql -U fortiflow -c "SELECT pg_size_pretty(pg_database_size('fortiflow'));"
```

## Troubleshooting Setup

See [troubleshooting.md](troubleshooting.md) for common issues and solutions.
