#!/bin/bash
set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
VPS_HOST="72.61.166.22"
VPS_USER="${VPS_USER:-root}"
VPS_PATH="/opt/fortiflow/backend"
LOCAL_PATH="$(pwd)"
BACKUP_DIR="backups"

# Functions
log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

check_prerequisites() {
    log_info "Checking prerequisites..."

    # Check if we're in backend directory
    if [[ ! -f "main.py" ]]; then
        log_error "Must be run from backend directory (main.py not found)"
        exit 1
    fi

    # Check if .env exists
    if [[ ! -f ".env" ]]; then
        log_error ".env file not found. Copy from .env.example and configure it."
        exit 1
    fi

    # Check SSH connection
    if ! ssh -o ConnectTimeout=5 "${VPS_USER}@${VPS_HOST}" "echo 'SSH OK'" &> /dev/null; then
        log_error "Cannot connect to VPS at ${VPS_USER}@${VPS_HOST}"
        exit 1
    fi

    log_info "Prerequisites check passed"
}

run_tests() {
    log_info "Running tests..."

    if [[ -d "venv" ]]; then
        source venv/bin/activate
        if pytest -v; then
            log_info "Tests passed"
        else
            log_error "Tests failed. Aborting deployment."
            exit 1
        fi
    else
        log_warn "No venv found, skipping tests"
    fi
}

backup_database() {
    log_info "Creating database backup on VPS..."

    ssh "${VPS_USER}@${VPS_HOST}" "bash -s" << 'ENDSSH'
        cd /opt/fortiflow/backend
        mkdir -p backups
        BACKUP_FILE="backups/backup_$(date +%Y%m%d_%H%M%S).sql"

        # Backup PostgreSQL using docker exec
        docker exec fortiflow_postgres pg_dump -U fortiflow fortiflow > "$BACKUP_FILE"

        if [[ -f "$BACKUP_FILE" ]]; then
            echo "Backup created: $BACKUP_FILE"

            # Keep only last 10 backups
            cd backups
            ls -t backup_*.sql | tail -n +11 | xargs -r rm
        else
            echo "Backup failed!"
            exit 1
        fi
ENDSSH

    if [[ $? -eq 0 ]]; then
        log_info "Database backup completed"
    else
        log_error "Database backup failed. Aborting deployment."
        exit 1
    fi
}

sync_code() {
    log_info "Syncing code to VPS..."

    # Create remote directory if it doesn't exist
    ssh "${VPS_USER}@${VPS_HOST}" "mkdir -p ${VPS_PATH}"

    # Rsync with exclusions
    rsync -avz --delete \
        --exclude 'venv/' \
        --exclude '__pycache__/' \
        --exclude '*.pyc' \
        --exclude '.pytest_cache/' \
        --exclude 'htmlcov/' \
        --exclude '.coverage' \
        --exclude 'fortiflow.db' \
        --exclude 'test_*.db' \
        "${LOCAL_PATH}/" "${VPS_USER}@${VPS_HOST}:${VPS_PATH}/"

    if [[ $? -eq 0 ]]; then
        log_info "Code sync completed"
    else
        log_error "Code sync failed"
        exit 1
    fi
}

rebuild_containers() {
    log_info "Rebuilding and restarting Docker containers..."

    ssh "${VPS_USER}@${VPS_HOST}" "bash -s" << 'ENDSSH'
        cd /opt/fortiflow/backend

        # Rebuild backend image
        docker-compose build backend

        # Restart services
        docker-compose down backend
        docker-compose up -d backend

        # Wait for backend to be healthy
        echo "Waiting for backend to be healthy..."
        for i in {1..30}; do
            if docker exec fortiflow_backend curl -f http://localhost:8000/health &> /dev/null; then
                echo "Backend is healthy"
                exit 0
            fi
            echo "Waiting... ($i/30)"
            sleep 2
        done

        echo "Backend failed to become healthy"
        exit 1
ENDSSH

    if [[ $? -eq 0 ]]; then
        log_info "Containers rebuilt successfully"
    else
        log_error "Container rebuild failed"
        exit 1
    fi
}

run_migrations() {
    log_info "Running database migrations..."

    ssh "${VPS_USER}@${VPS_HOST}" "bash -s" << 'ENDSSH'
        cd /opt/fortiflow/backend

        # Run any pending migrations
        for migration in scripts/migrate_*.py; do
            if [[ -f "$migration" ]]; then
                echo "Running migration: $migration"
                docker exec fortiflow_backend python "$migration" || true
            fi
        done
ENDSSH

    log_info "Migrations completed"
}

health_check() {
    log_info "Running health checks..."

    # Check health endpoint
    if curl -f "http://${VPS_HOST}/health" &> /dev/null; then
        log_info "✓ Health endpoint responding"
    else
        log_error "✗ Health endpoint not responding"
        exit 1
    fi

    # Check Docker logs for errors
    log_info "Checking Docker logs for errors..."
    ssh "${VPS_USER}@${VPS_HOST}" "docker logs --tail 50 fortiflow_backend 2>&1 | grep -i error || echo 'No errors found'"

    log_info "Health checks passed"
}

main() {
    echo "======================================"
    echo "  FortiFlow Backend Deployment"
    echo "======================================"
    echo ""

    check_prerequisites
    run_tests
    backup_database
    sync_code
    rebuild_containers
    run_migrations
    health_check

    echo ""
    log_info "🎉 Deployment completed successfully!"
    log_info "Backend URL: http://${VPS_HOST}"
    log_info "API Docs: http://${VPS_HOST}/docs"
    echo ""
}

# Run main function
main "$@"
