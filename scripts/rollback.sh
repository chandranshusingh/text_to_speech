#!/bin/bash

# TTS Enterprise Platform - Automated Rollback Script
# This script handles emergency rollbacks and deployment recovery

set -euo pipefail

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ENVIRONMENT="${ENVIRONMENT:-staging}"
NAMESPACE="${NAMESPACE:-$ENVIRONMENT}"
ROLLBACK_TIMEOUT="${ROLLBACK_TIMEOUT:-300}"
VERIFICATION_TIMEOUT="${VERIFICATION_TIMEOUT:-180}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

# Error handling
cleanup() {
    local exit_code=$?
    if [ $exit_code -ne 0 ]; then
        log_error "Rollback script failed with exit code $exit_code"
        send_notification "error" "🚨 Rollback script failed for $ENVIRONMENT environment"
    fi
    exit $exit_code
}

trap cleanup EXIT

# Utility functions
check_prerequisites() {
    log_info "Checking rollback prerequisites..."
    
    local required_tools=("kubectl" "jq" "curl")
    for tool in "${required_tools[@]}"; do
        if ! command -v "$tool" &> /dev/null; then
            log_error "$tool is required but not installed"
            exit 1
        fi
    done
    
    # Check kubectl context
    local current_context=$(kubectl config current-context)
    log_info "Current kubectl context: $current_context"
    
    # Verify namespace exists
    if ! kubectl get namespace "$NAMESPACE" &> /dev/null; then
        log_error "Namespace $NAMESPACE does not exist"
        exit 1
    fi
    
    log_success "Prerequisites check passed"
}

get_current_deployment_info() {
    log_info "Getting current deployment information..."
    
    # Get current active environment
    local current_version=$(kubectl get service tts-service -n "$NAMESPACE" -o jsonpath='{.spec.selector.version}' 2>/dev/null || echo "unknown")
    
    # Get deployment status for both environments
    local blue_status=$(kubectl get deployment tts-app-blue -n "$NAMESPACE" -o jsonpath='{.status.readyReplicas}/{.spec.replicas}' 2>/dev/null || echo "0/0")
    local green_status=$(kubectl get deployment tts-app-green -n "$NAMESPACE" -o jsonpath='{.status.readyReplicas}/{.spec.replicas}' 2>/dev/null || echo "0/0")
    
    # Get image versions
    local blue_image=$(kubectl get deployment tts-app-blue -n "$NAMESPACE" -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null || echo "unknown")
    local green_image=$(kubectl get deployment tts-app-green -n "$NAMESPACE" -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null || echo "unknown")
    
    echo "Current active environment: $current_version"
    echo "Blue deployment: $blue_status (Image: $blue_image)"
    echo "Green deployment: $green_status (Image: $green_image)"
    
    # Return current version for use by other functions
    echo "$current_version"
}

get_rollback_target() {
    local current_env="$1"
    
    if [ "$current_env" = "blue" ]; then
        echo "green"
    elif [ "$current_env" = "green" ]; then
        echo "blue"
    else
        log_error "Unknown current environment: $current_env"
        exit 1
    fi
}

check_rollback_target_health() {
    local target_env="$1"
    
    log_info "Checking health of rollback target environment: $target_env"
    
    # Check if deployment exists and has ready replicas
    local ready_replicas=$(kubectl get deployment "tts-app-$target_env" -n "$NAMESPACE" -o jsonpath='{.status.readyReplicas}' 2>/dev/null || echo "0")
    local desired_replicas=$(kubectl get deployment "tts-app-$target_env" -n "$NAMESPACE" -o jsonpath='{.spec.replicas}' 2>/dev/null || echo "0")
    
    if [ "$ready_replicas" = "0" ] || [ "$desired_replicas" = "0" ]; then
        log_error "Rollback target environment $target_env has no ready replicas ($ready_replicas/$desired_replicas)"
        return 1
    fi
    
    # Test health endpoint of target environment
    local health_status=$(kubectl run rollback-health-check-$target_env \
        --image=curlimages/curl \
        --rm -i --restart=Never \
        --timeout=30s \
        -- curl -s -o /dev/null -w "%{http_code}" \
        "http://tts-service-$target_env.$NAMESPACE.svc.cluster.local:8000/health" 2>/dev/null || echo "000")
    
    if [ "$health_status" = "200" ]; then
        log_success "Rollback target environment $target_env is healthy"
        return 0
    else
        log_error "Rollback target environment $target_env health check failed (HTTP $health_status)"
        return 1
    fi
}

perform_traffic_switch() {
    local target_env="$1"
    
    log_info "Switching traffic to $target_env environment..."
    
    # Update service selector to point to target environment
    kubectl patch service tts-service \
        -p "{\"spec\":{\"selector\":{\"version\":\"$target_env\"}}}" \
        -n "$NAMESPACE"
    
    if [ $? -eq 0 ]; then
        log_success "Traffic switched to $target_env environment"
        return 0
    else
        log_error "Failed to switch traffic to $target_env environment"
        return 1
    fi
}

verify_rollback() {
    local target_env="$1"
    local max_attempts=30
    local attempt=1
    
    log_info "Verifying rollback to $target_env environment..."
    
    # Wait for traffic switch to propagate
    sleep 10
    
    while [ $attempt -le $max_attempts ]; do
        log_info "Verification attempt $attempt/$max_attempts"
        
        # Check service selector
        local current_selector=$(kubectl get service tts-service -n "$NAMESPACE" -o jsonpath='{.spec.selector.version}')
        if [ "$current_selector" != "$target_env" ]; then
            log_warning "Service selector not updated yet. Expected: $target_env, Got: $current_selector"
            sleep 5
            ((attempt++))
            continue
        fi
        
        # Test health endpoint through main service
        local health_status=$(kubectl run rollback-verify-$attempt \
            --image=curlimages/curl \
            --rm -i --restart=Never \
            --timeout=30s \
            -- curl -s -o /dev/null -w "%{http_code}" \
            "http://tts-service.$NAMESPACE.svc.cluster.local:8000/health" 2>/dev/null || echo "000")
        
        if [ "$health_status" = "200" ]; then
            log_success "Rollback verification passed"
            return 0
        fi
        
        log_warning "Health check failed (HTTP $health_status), retrying in 10 seconds..."
        sleep 10
        ((attempt++))
    done
    
    log_error "Rollback verification failed after $max_attempts attempts"
    return 1
}

run_post_rollback_tests() {
    local target_env="$1"
    
    log_info "Running post-rollback tests..."
    
    # Test TTS generation functionality
    local tts_status=$(kubectl run post-rollback-test \
        --image=curlimages/curl \
        --rm -i --restart=Never \
        --timeout=60s \
        -- curl -s -o /dev/null -w "%{http_code}" -X POST \
        -H "Content-Type: application/json" \
        -d '{"text":"Rollback test message","voice_description":"test voice"}' \
        "http://tts-service.$NAMESPACE.svc.cluster.local:8000/generate-speech" 2>/dev/null || echo "000")
    
    if [ "$tts_status" = "200" ]; then
        log_success "Post-rollback TTS functionality test passed"
    else
        log_warning "Post-rollback TTS functionality test failed (HTTP $tts_status)"
    fi
    
    # Test available voices endpoint
    local voices_status=$(kubectl run post-rollback-voices-test \
        --image=curlimages/curl \
        --rm -i --restart=Never \
        --timeout=30s \
        -- curl -s -o /dev/null -w "%{http_code}" \
        "http://tts-service.$NAMESPACE.svc.cluster.local:8000/available-voices" 2>/dev/null || echo "000")
    
    if [ "$voices_status" = "200" ]; then
        log_success "Post-rollback voices endpoint test passed"
    else
        log_warning "Post-rollback voices endpoint test failed (HTTP $voices_status)"
    fi
}

create_rollback_record() {
    local current_env="$1"
    local target_env="$2"
    local reason="$3"
    
    log_info "Creating rollback record..."
    
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    local record_file="/tmp/rollback-record-$(date +%Y%m%d-%H%M%S).json"
    
    cat > "$record_file" << EOF
{
  "timestamp": "$timestamp",
  "environment": "$ENVIRONMENT",
  "namespace": "$NAMESPACE",
  "rollback_from": "$current_env",
  "rollback_to": "$target_env",
  "reason": "$reason",
  "initiated_by": "${USER:-system}",
  "status": "completed"
}
EOF
    
    log_info "Rollback record created: $record_file"
    
    # Upload to S3 if configured
    if [ -n "${S3_ROLLBACK_BUCKET:-}" ]; then
        aws s3 cp "$record_file" "s3://$S3_ROLLBACK_BUCKET/rollback-records/" 2>/dev/null || true
    fi
}

send_notification() {
    local status="$1"
    local message="$2"
    
    if [ -n "${SLACK_WEBHOOK_URL:-}" ]; then
        local color
        case "$status" in
            "success") color="good" ;;
            "warning") color="warning" ;;
            "error") color="danger" ;;
            *) color="good" ;;
        esac
        
        curl -X POST -H 'Content-type: application/json' \
            --data "{\"attachments\":[{\"color\":\"$color\",\"text\":\"$message\"}]}" \
            "$SLACK_WEBHOOK_URL" &>/dev/null || true
    fi
}

# Rollback strategies
emergency_rollback() {
    local reason="${1:-Emergency rollback}"
    
    log_warning "Initiating emergency rollback..."
    send_notification "warning" "🚨 Emergency rollback initiated for $ENVIRONMENT environment"
    
    local current_env=$(get_current_deployment_info | tail -1)
    local target_env=$(get_rollback_target "$current_env")
    
    log_info "Emergency rollback: $current_env → $target_env"
    
    # Skip health checks in emergency mode - just switch traffic
    if perform_traffic_switch "$target_env"; then
        # Quick verification
        sleep 15
        local health_status=$(kubectl run emergency-verify \
            --image=curlimages/curl \
            --rm -i --restart=Never \
            --timeout=30s \
            -- curl -s -o /dev/null -w "%{http_code}" \
            "http://tts-service.$NAMESPACE.svc.cluster.local:8000/health" 2>/dev/null || echo "000")
        
        if [ "$health_status" = "200" ]; then
            log_success "Emergency rollback completed successfully"
            create_rollback_record "$current_env" "$target_env" "$reason"
            send_notification "success" "✅ Emergency rollback completed: $current_env → $target_env"
        else
            log_error "Emergency rollback verification failed"
            send_notification "error" "🚨 Emergency rollback verification failed"
            exit 1
        fi
    else
        log_error "Emergency rollback failed"
        send_notification "error" "🚨 Emergency rollback failed"
        exit 1
    fi
}

safe_rollback() {
    local reason="${1:-Safe rollback}"
    
    log_info "Initiating safe rollback..."
    send_notification "warning" "⚠️ Safe rollback initiated for $ENVIRONMENT environment"
    
    local current_env=$(get_current_deployment_info | tail -1)
    local target_env=$(get_rollback_target "$current_env")
    
    log_info "Safe rollback: $current_env → $target_env"
    
    # Check rollback target health
    if ! check_rollback_target_health "$target_env"; then
        log_error "Rollback target environment is not healthy. Aborting safe rollback."
        send_notification "error" "🚨 Safe rollback aborted - target environment unhealthy"
        exit 1
    fi
    
    # Perform traffic switch
    if ! perform_traffic_switch "$target_env"; then
        log_error "Failed to switch traffic during safe rollback"
        send_notification "error" "🚨 Safe rollback failed - traffic switch error"
        exit 1
    fi
    
    # Verify rollback
    if ! verify_rollback "$target_env"; then
        log_error "Safe rollback verification failed"
        send_notification "error" "🚨 Safe rollback verification failed"
        exit 1
    fi
    
    # Run post-rollback tests
    run_post_rollback_tests "$target_env"
    
    # Create rollback record
    create_rollback_record "$current_env" "$target_env" "$reason"
    
    log_success "Safe rollback completed successfully"
    send_notification "success" "✅ Safe rollback completed: $current_env → $target_env"
}

# Main function
main() {
    local command="${1:-safe}"
    local reason="${2:-Manual rollback}"
    
    log_info "Starting rollback process..."
    log_info "Environment: $ENVIRONMENT"
    log_info "Namespace: $NAMESPACE"
    log_info "Rollback type: $command"
    log_info "Reason: $reason"
    
    check_prerequisites
    
    case "$command" in
        "emergency")
            emergency_rollback "$reason"
            ;;
        "safe")
            safe_rollback "$reason"
            ;;
        "status")
            get_current_deployment_info
            ;;
        *)
            echo "Usage: $0 {emergency|safe|status} [reason]"
            echo "  emergency - Fast rollback without health checks"
            echo "  safe      - Full rollback with health checks and verification"
            echo "  status    - Show current deployment status"
            echo ""
            echo "Examples:"
            echo "  $0 emergency 'Critical production issue'"
            echo "  $0 safe 'Performance degradation detected'"
            echo "  $0 status"
            exit 1
            ;;
    esac
}

# Script execution
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi
































