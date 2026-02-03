# Deployment Troubleshooting

Common issues and solutions for FortiFlow backend deployment.

## SSH Connection Issues

### Cannot connect to VPS

```bash
# Error: Connection refused or timeout
ssh root@72.61.166.22
```

**Solutions:**

1. Check VPS is online:
   ```bash
   ping 72.61.166.22
   ```

2. Verify SSH service is running (if you have console access):
   ```bash
   systemctl status sshd
   systemctl start sshd
   ```

3. Check firewall allows SSH:
   ```bash
   ufw status
   ufw allow 22/tcp
   ```

4. Try with verbose mode to see details:
   ```bash
   ssh -vvv root@72.61.166.22
   ```

### Permission denied (publickey)

**Solution:** Add SSH key to VPS:
```bash
ssh-copy-id root@72.61.166.22
# Or manually copy ~/.ssh/id_rsa.pub to VPS ~/.ssh/authorized_keys
```

## Docker Issues

### Container fails to start

**Check logs:**
```bash
ssh root@72.61.166.22 "docker logs fortiflow_backend"
```

**Common causes:**

1. **Port already in use:**
   ```bash
   # Find process using port
   lsof -i :8000
   # Kill process
   kill -9 <PID>
   ```

2. **Missing environment variables:**
   ```bash
   # Verify .env exists
   ssh root@72.61.166.22 "cat /opt/fortiflow/backend/.env"
   ```

3. **Database not ready:**
   ```bash
   # Check PostgreSQL health
   ssh root@72.61.166.22 "docker exec fortiflow_postgres pg_isready -U fortiflow"
   ```

### Docker Compose errors

**Error: "Couldn't connect to Docker daemon"**

```bash
# Restart Docker service
ssh root@72.61.166.22 "systemctl restart docker"
```

**Error: "network not found"**

```bash
# Recreate network
ssh root@72.61.166.22 "cd /opt/fortiflow/backend && docker-compose down && docker-compose up -d"
```

### Container healthy but not responding

**Check if backend is actually listening:**
```bash
ssh root@72.61.166.22 "docker exec fortiflow_backend curl -f http://localhost:8000/health"
```

**Check Nginx proxy:**
```bash
ssh root@72.61.166.22 "docker logs fortiflow_nginx"
```

## Database Issues

### Migrations fail

**Error: "relation already exists"**

```bash
# Migration script trying to create existing table/column
# Solution: Check database schema first
ssh root@72.61.166.22 "docker exec fortiflow_postgres psql -U fortiflow -d fortiflow -c '\d users'"
```

**Manually add missing column:**
```bash
ssh root@72.61.166.22 "docker exec -i fortiflow_postgres psql -U fortiflow -d fortiflow" << 'EOF'
ALTER TABLE users ADD COLUMN IF NOT EXISTS subscription_tier VARCHAR DEFAULT 'free';
EOF
```

### Database connection refused

**Check database container:**
```bash
ssh root@72.61.166.22 "docker ps | grep postgres"
ssh root@72.61.166.22 "docker logs fortiflow_postgres"
```

**Verify DATABASE_URL in .env:**
```bash
# Format: postgresql://user:password@postgres:5432/fortiflow
# Note: host is "postgres" (Docker network name), not "localhost"
```

### Database out of disk space

**Check disk usage:**
```bash
ssh root@72.61.166.22 "df -h"
ssh root@72.61.166.22 "docker system df"
```

**Clean up:**
```bash
# Remove old Docker images/containers
ssh root@72.61.166.22 "docker system prune -a"

# Remove old backups (keep last 10)
ssh root@72.61.166.22 "cd /opt/fortiflow/backend/backups && ls -t backup_*.sql | tail -n +11 | xargs rm"
```

## Application Errors

### 500 Internal Server Error

**Check backend logs:**
```bash
ssh root@72.61.166.22 "docker logs --tail 100 fortiflow_backend | grep -i error"
```

**Common causes:**

1. **Missing SECRET_KEY:**
   ```bash
   # Add to .env
   SECRET_KEY=$(openssl rand -hex 32)
   ```

2. **Invalid Stripe keys:**
   ```bash
   # Verify Stripe keys in .env
   # Test mode: sk_test_... / pk_test_...
   # Live mode: sk_live_... / pk_live_...
   ```

3. **Database schema outdated:**
   ```bash
   # Run all migrations
   ssh root@72.61.166.22 "cd /opt/fortiflow/backend && for f in scripts/migrate_*.py; do docker exec fortiflow_backend python \$f; done"
   ```

### CORS errors from frontend

**Verify CORS configuration:**
```python
# In backend/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Check Nginx not adding duplicate CORS headers:**
```nginx
# In nginx.conf - CORS should be handled by FastAPI, not Nginx
# Remove any add_header Access-Control-* directives
```

### JWT token validation fails

**Common causes:**

1. **SECRET_KEY mismatch** between old and new deployment
   - Users need to re-login after SECRET_KEY change

2. **Token expired** (default: 7 days)
   - Check token expiry in auth.py

3. **Wrong token format:**
   ```bash
   # Frontend must send: Authorization: Bearer <token>
   # Check browser network tab for correct header
   ```

## Deployment Script Errors

### Rsync fails

**Error: "rsync: command not found"**

```bash
# Install rsync on VPS
ssh root@72.61.166.22 "apt-get update && apt-get install -y rsync"
```

**Error: "Permission denied"**

```bash
# Check VPS directory permissions
ssh root@72.61.166.22 "ls -ld /opt/fortiflow/backend"
# Fix permissions
ssh root@72.61.166.22 "chown -R root:root /opt/fortiflow/backend"
```

### Tests fail before deployment

```bash
# Run tests locally to see detailed output
cd backend
source venv/bin/activate
pytest -v -s

# Common fixes:
# - Update dependencies: pip install -r requirements.txt
# - Check Python version: python --version (must be 3.10-3.12)
```

### Health check fails after deployment

**Wait longer for startup:**
```bash
# Backend can take 30-60s to be fully ready
# Check if it's still starting
ssh root@72.61.166.22 "docker logs --tail 20 fortiflow_backend"
```

**Manual health check:**
```bash
curl -v http://72.61.166.22/health
# Look for response code 200 and {"status": "healthy"}
```

## Rollback Issues

### Backup file not found

**List available backups:**
```bash
ssh root@72.61.166.22 "ls -lth /opt/fortiflow/backend/backups/"
```

**Use most recent backup:**
```bash
LATEST=$(ssh root@72.61.166.22 "ls -t /opt/fortiflow/backend/backups/backup_*.sql | head -1 | xargs basename")
.claude/skills/backend-deploy/scripts/rollback.sh "$LATEST"
```

### Rollback fails mid-process

**Manually restore database:**
```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend
docker exec -i fortiflow_postgres psql -U fortiflow fortiflow < backups/backup_20240115_143022.sql
docker-compose restart backend
```

## Stripe Integration Issues

### Webhook not receiving events

**Check webhook endpoint accessible:**
```bash
curl http://72.61.166.22/api/subscriptions/webhook
# Should return 405 Method Not Allowed (expects POST)
```

**Verify webhook secret:**
```bash
# In Stripe Dashboard → Developers → Webhooks
# Copy signing secret to .env as STRIPE_WEBHOOK_SECRET
```

**Test webhook locally:**
```bash
stripe listen --forward-to http://72.61.166.22/api/subscriptions/webhook
stripe trigger customer.subscription.created
```

### Payment succeeds but subscription not activated

**Check logs for webhook processing:**
```bash
ssh root@72.61.166.22 "docker logs fortiflow_backend | grep -i stripe"
```

**Manually check subscription in database:**
```bash
ssh root@72.61.166.22 "docker exec -i fortiflow_postgres psql -U fortiflow -d fortiflow" << 'EOF'
SELECT * FROM subscriptions WHERE user_id = <USER_ID>;
SELECT subscription_tier FROM users WHERE id = <USER_ID>;
EOF
```

## Email Issues

### Emails not sending

**Check SendGrid configuration:**
```bash
# Verify in .env
USE_REAL_EMAIL=true
SENDGRID_API_KEY=SG.xxx  # Must start with SG.
FROM_EMAIL=noreply@fortiflow.com
```

**Test SendGrid API key:**
```bash
curl --request POST \
  --url https://api.sendgrid.com/v3/mail/send \
  --header "Authorization: Bearer $SENDGRID_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{"personalizations":[{"to":[{"email":"test@example.com"}]}],"from":{"email":"noreply@fortiflow.com"},"subject":"Test","content":[{"type":"text/plain","value":"Test email"}]}'
```

**Check backend logs:**
```bash
ssh root@72.61.166.22 "docker logs fortiflow_backend | grep -i email"
```

## Performance Issues

### Slow response times

**Check resource usage:**
```bash
ssh root@72.61.166.22 "docker stats --no-stream"
```

**Check database performance:**
```bash
ssh root@72.61.166.22 "docker exec fortiflow_postgres psql -U fortiflow -d fortiflow -c 'SELECT * FROM pg_stat_activity;'"
```

**Optimize database:**
```bash
ssh root@72.61.166.22 "docker exec fortiflow_postgres psql -U fortiflow -d fortiflow -c 'VACUUM ANALYZE;'"
```

### Out of memory

**Check memory usage:**
```bash
ssh root@72.61.166.22 "free -h"
```

**Add swap space:**
```bash
ssh root@72.61.166.22 "fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile"
```

## Emergency Procedures

### Complete service restart

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend
docker-compose down
docker-compose up -d
```

### Nuclear option: Full rebuild

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend

# Backup database first!
docker exec fortiflow_postgres pg_dump -U fortiflow fortiflow > backups/emergency_backup.sql

# Remove everything
docker-compose down -v
docker system prune -a -f

# Rebuild
docker-compose up -d

# Restore database
docker exec -i fortiflow_postgres psql -U fortiflow fortiflow < backups/emergency_backup.sql
```

## Getting Help

1. **Check logs first:**
   ```bash
   ssh root@72.61.166.22 "docker logs --tail 100 fortiflow_backend"
   ```

2. **Check health status:**
   ```bash
   .claude/skills/backend-deploy/scripts/health-check.sh
   ```

3. **Review recent changes:**
   ```bash
   git log --oneline -10
   ```

4. **Create issue with:**
   - Error messages from logs
   - Steps to reproduce
   - Recent changes/deployments
   - Health check output
