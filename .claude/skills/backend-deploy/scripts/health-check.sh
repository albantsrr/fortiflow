#!/bin/bash

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
VPS_HOST="72.61.166.22"
VPS_USER="${VPS_USER:-root}"

log_info() { echo -e "${GREEN}✓${NC} $1"; }
log_error() { echo -e "${RED}✗${NC} $1"; }
log_warn() { echo -e "${YELLOW}⚠${NC} $1"; }

check_health_endpoint() {
    echo "Checking health endpoint..."
    if curl -sf "http://${VPS_HOST}/health" > /dev/null; then
        log_info "Health endpoint responding"
        return 0
    else
        log_error "Health endpoint not responding"
        return 1
    fi
}

check_api_docs() {
    echo "Checking API docs..."
    if curl -sf "http://${VPS_HOST}/docs" > /dev/null; then
        log_info "API docs accessible"
        return 0
    else
        log_error "API docs not accessible"
        return 1
    fi
}

check_docker_containers() {
    echo "Checking Docker containers..."
    ssh "${VPS_USER}@${VPS_HOST}" "bash -s" << 'ENDSSH'
        # Check if containers are running
        if docker ps | grep -q "fortiflow_backend"; then
            echo "✓ Backend container running"
        else
            echo "✗ Backend container not running"
            exit 1
        fi

        if docker ps | grep -q "fortiflow_postgres"; then
            echo "✓ PostgreSQL container running"
        else
            echo "✗ PostgreSQL container not running"
            exit 1
        fi

        if docker ps | grep -q "fortiflow_nginx"; then
            echo "✓ Nginx container running"
        else
            echo "✗ Nginx container not running"
            exit 1
        fi
ENDSSH
    return $?
}

check_docker_logs() {
    echo "Checking Docker logs for errors..."
    ssh "${VPS_USER}@${VPS_HOST}" "bash -s" << 'ENDSSH'
        echo "Recent backend logs:"
        docker logs --tail 20 fortiflow_backend 2>&1

        echo ""
        echo "Checking for critical errors..."
        ERROR_COUNT=$(docker logs --tail 100 fortiflow_backend 2>&1 | grep -i "error\|exception\|failed" | wc -l)

        if [[ $ERROR_COUNT -gt 0 ]]; then
            echo "⚠ Found $ERROR_COUNT potential errors in logs"
        else
            echo "✓ No critical errors in recent logs"
        fi
ENDSSH
}

check_database_connection() {
    echo "Checking database connection..."
    ssh "${VPS_USER}@${VPS_HOST}" "bash -s" << 'ENDSSH'
        if docker exec fortiflow_postgres pg_isready -U fortiflow > /dev/null 2>&1; then
            echo "✓ PostgreSQL accepting connections"
        else
            echo "✗ PostgreSQL not accepting connections"
            exit 1
        fi
ENDSSH
    return $?
}

test_api_endpoints() {
    echo "Testing critical API endpoints..."

    # Test health
    if curl -sf "http://${VPS_HOST}/health" > /dev/null; then
        log_info "GET /health - OK"
    else
        log_error "GET /health - FAIL"
    fi

    # Test docs
    if curl -sf "http://${VPS_HOST}/docs" > /dev/null; then
        log_info "GET /docs - OK"
    else
        log_error "GET /docs - FAIL"
    fi
}

main() {
    echo "======================================"
    echo "  FortiFlow Health Check"
    echo "======================================"
    echo ""

    FAILED=0

    check_health_endpoint || ((FAILED++))
    echo ""

    check_api_docs || ((FAILED++))
    echo ""

    check_docker_containers || ((FAILED++))
    echo ""

    check_database_connection || ((FAILED++))
    echo ""

    check_docker_logs
    echo ""

    test_api_endpoints
    echo ""

    if [[ $FAILED -eq 0 ]]; then
        log_info "All checks passed! 🎉"
        exit 0
    else
        log_error "$FAILED check(s) failed"
        exit 1
    fi
}

main "$@"
