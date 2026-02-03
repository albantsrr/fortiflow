#!/bin/bash
set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

# Configuration
VPS_HOST="72.61.166.22"
VPS_USER="${VPS_USER:-root}"
VPS_PATH="/opt/fortiflow/backend"

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

backup_database() {
    log_info "Creating database backup..."

    ssh "${VPS_USER}@${VPS_HOST}" "bash -s" << 'ENDSSH'
        cd /opt/fortiflow/backend
        mkdir -p backups

        BACKUP_FILE="backups/backup_$(date +%Y%m%d_%H%M%S).sql"

        # Create backup
        docker exec fortiflow_postgres pg_dump -U fortiflow fortiflow > "$BACKUP_FILE"

        if [[ -f "$BACKUP_FILE" ]]; then
            SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
            echo "✓ Backup created: $BACKUP_FILE ($SIZE)"

            # Keep only last 10 backups
            cd backups
            ls -t backup_*.sql | tail -n +11 | xargs -r rm
            echo "✓ Old backups cleaned (keeping last 10)"
        else
            echo "✗ Backup failed"
            exit 1
        fi
ENDSSH

    if [[ $? -eq 0 ]]; then
        log_info "Backup completed successfully"
    else
        log_error "Backup failed"
        exit 1
    fi
}

download_backup() {
    local backup_name="$1"

    if [[ -z "$backup_name" ]]; then
        log_error "No backup name specified"
        exit 1
    fi

    log_info "Downloading backup: $backup_name"

    mkdir -p ./backups
    scp "${VPS_USER}@${VPS_HOST}:${VPS_PATH}/backups/${backup_name}" ./backups/

    if [[ $? -eq 0 ]]; then
        log_info "Backup downloaded to ./backups/${backup_name}"
    else
        log_error "Download failed"
        exit 1
    fi
}

list_backups() {
    log_info "Available backups on VPS:"
    ssh "${VPS_USER}@${VPS_HOST}" "ls -lth ${VPS_PATH}/backups/backup_*.sql 2>/dev/null | head -10" || {
        log_error "No backups found"
    }
}

main() {
    case "${1:-backup}" in
        backup)
            backup_database
            ;;
        list)
            list_backups
            ;;
        download)
            download_backup "$2"
            ;;
        *)
            echo "Usage: $0 {backup|list|download <filename>}"
            echo ""
            echo "Commands:"
            echo "  backup           Create a new database backup on VPS"
            echo "  list             List available backups"
            echo "  download <file>  Download a backup file to local machine"
            exit 1
            ;;
    esac
}

main "$@"
