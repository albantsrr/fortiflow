#!/bin/bash
set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
VPS_HOST="72.61.166.22"
VPS_USER="${VPS_USER:-root}"
VPS_PATH="/opt/fortiflow/backend"

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

list_backups() {
    log_info "Available database backups:"
    ssh "${VPS_USER}@${VPS_HOST}" "ls -lth ${VPS_PATH}/backups/backup_*.sql 2>/dev/null | head -10" || {
        log_error "No backups found"
        exit 1
    }
}

rollback_database() {
    local backup_file="$1"

    if [[ -z "$backup_file" ]]; then
        log_error "No backup file specified"
        list_backups
        exit 1
    fi

    log_warn "Rolling back database to: $backup_file"
    read -p "Are you sure? This will overwrite current data (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "Rollback cancelled"
        exit 0
    fi

    ssh "${VPS_USER}@${VPS_HOST}" "bash -s" << ENDSSH
        cd ${VPS_PATH}

        # Check if backup exists
        if [[ ! -f "backups/$backup_file" ]]; then
            echo "Backup file not found: backups/$backup_file"
            exit 1
        fi

        # Restore database
        echo "Restoring database from backups/$backup_file..."
        docker exec -i fortiflow_postgres psql -U fortiflow fortiflow < "backups/$backup_file"

        if [[ \$? -eq 0 ]]; then
            echo "Database restored successfully"
        else
            echo "Database restore failed"
            exit 1
        fi
ENDSSH

    if [[ $? -eq 0 ]]; then
        log_info "✅ Rollback completed successfully"
    else
        log_error "Rollback failed"
        exit 1
    fi
}

restart_services() {
    log_info "Restarting services..."

    ssh "${VPS_USER}@${VPS_HOST}" "cd ${VPS_PATH} && docker-compose restart backend"

    if [[ $? -eq 0 ]]; then
        log_info "Services restarted"
    else
        log_error "Service restart failed"
        exit 1
    fi
}

main() {
    echo "======================================"
    echo "  FortiFlow Backend Rollback"
    echo "======================================"
    echo ""

    if [[ -z "$1" ]]; then
        list_backups
        echo ""
        echo "Usage: $0 <backup_filename>"
        echo "Example: $0 backup_20240115_143022.sql"
        exit 1
    fi

    rollback_database "$1"
    restart_services

    log_info "🔄 Rollback completed. Check http://${VPS_HOST}/health"
}

main "$@"
