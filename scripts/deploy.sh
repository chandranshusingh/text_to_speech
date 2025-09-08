#!/bin/bash

# TTS Enterprise Platform - Automated Deployment Script
# This script handles blue-green deployments with automated rollback

set -euo pipefail

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ENVIRONMENT="${ENVIRONMENT:-staging}"
NAMESPACE="${NAMESPACE:-$ENVIRONMENT}"
DEPLOYMENT_TIMEOUT="${DEPLOYMENT_TIMEOUT:-600}"
HEALTH_CHECK_TIMEOUT="${HEALTH_CHECK_TIMEOUT:-300}"
ROLLBACK_ON_FAILURE="${ROLLBACK_ON_FAILURE:-true}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Error handling
cleanup() {
    local exit_code=$?
    if [ $exit_code -ne 0 ]; then
        log_error "Deployment failed with exit code $exit_code"
        if [ "$ROLLBACK_ON_FAILURE" = "true" ]; then
            log_warning "Initiating automatic rollback..."
            rollback_deployment
        fi
    fi
    exit $exit_code
}

trap cleanup EXIT

# Utility functions
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check required tools
    local required_tools=("kubectl" "helm" "docker" "jq" "curl")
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
        log_info "Creating namespace: $NAMESPACE"
        kubectl create namespace "$NAMESPACE"
    fi
    
    log_success "Prerequisites check passed"
}

get_current_deployment() {
    local current_version=$(kubectl get service tts-service -n "$NAMESPACE" -o jsonpath='{.spec.selector.version}' 2>/dev/null || echo "")
    if [ -z "$current_version" ]; then
        echo "blue"  # Default to blue if no current deployment
    else
        echo "$current_version"
    fi
}

get_target_deployment() {
    local current=$(get_current_deployment)
    if [ "$current" = "blue" ]; then
        echo "green"
    else
        echo "blue"
    fi
}

build_and_push_image() {
    local image_tag="$1"
    
    log_info "Building and pushing Docker image: $image_tag"
    
    # Build image
    docker build -t "$image_tag" "$PROJECT_ROOT"
    
    # Push to registry
    docker push "$image_tag"
    
    log_success "Image built and pushed: $image_tag"
}

deploy_to_environment() {
    local target_env="$1"
    local image_tag="$2"
    
    log_info "Deploying to $target_env environment with image: $image_tag"
    
    # Update deployment with new image
    kubectl set image deployment/tts-app-$target_env tts-app="$image_tag" -n "$NAMESPACE"
    
    # Wait for rollout to complete
    log_info "Waiting for deployment rollout to complete..."
    kubectl rollout status deployment/tts-app-$target_env -n "$NAMESPACE" --timeout="${DEPLOYMENT_TIMEOUT}s"
    
    log_success "Deployment to $target_env completed"
}

run_health_checks() {
    local target_env="$1"
    local max_attempts=30
    local attempt=1
    
    log_info "Running health checks for $target_env environment..."
    
    while [ $attempt -le $max_attempts ]; do
        log_info "Health check attempt $attempt/$max_attempts"
        
        # Basic health check
        if kubectl run health-check-$target_env-$attempt \
            --image=curlimages/curl \
            --rm -i --restart=Never \
            --timeout=30s \
            -- curl -f "http://tts-service-$target_env.$NAMESPACE.svc.cluster.local:8000/health" &> /dev/null; then
            
            log_success "Health check passed for $target_env environment"
            return 0
        fi
        
        log_warning "Health check failed, retrying in 10 seconds..."
        sleep 10
        ((attempt++))
    done
    
    log_error "Health checks failed for $target_env environment"
    return 1
}

run_smoke_tests() {
    local target_env="$1"
    
    log_info "Running smoke tests for $target_env environment..."
    
    # Test TTS generation endpoint
    if kubectl run smoke-test-$target_env \
        --image=curlimages/curl \
        --rm -i --restart=Never \
        --timeout=60s \
        -- curl -f -X POST \
        -H "Content-Type: application/json" \
        -d '{"text":"Hello world","voice_description":"test"}' \
        "http://tts-service-$target_env.$NAMESPACE.svc.cluster.local:8000/generate-speech" &> /dev/null; then
        
        log_success "Smoke tests passed for $target_env environment"
        return 0
    else
        log_error "Smoke tests failed for $target_env environment"
        return 1
    fi
}

switch_traffic() {
    local target_env="$1"
    
    log_info "Switching traffic to $target_env environment..."
    
    # Update service selector to point to new environment
    kubectl patch service tts-service \
        -p "{\"spec\":{\"selector\":{\"version\":\"$target_env\"}}}" \
        -n "$NAMESPACE"
    
    # Wait for traffic switch to propagate
    sleep 30
    
    log_success "Traffic switched to $target_env environment"
}

verify_deployment() {
    local target_env="$1"
    
    log_info "Verifying deployment in $target_env environment..."
    
    # Verify service is pointing to correct environment
    local current_selector=$(kubectl get service tts-service -n "$NAMESPACE" -o jsonpath='{.spec.selector.version}')
    if [ "$current_selector" != "$target_env" ]; then
        log_error "Service selector verification failed. Expected: $target_env, Got: $current_selector"
        return 1
    fi
    
    # Run final health checks
    if ! run_health_checks "$target_env"; then
        return 1
    fi
    
    # Run performance test
    log_info "Running performance verification..."
    if kubectl run perf-test-$target_env \
        --image=curlimages/curl \
        --rm -i --restart=Never \
        --timeout=60s \
        -- curl -f -w "@curl-format.txt" \
        "http://tts-service.$NAMESPACE.svc.cluster.local:8000/health" &> /dev/null; then
        
        log_success "Performance verification passed"
    else
        log_warning "Performance verification failed, but deployment continues"
    fi
    
    log_success "Deployment verification completed for $target_env environment"
}

rollback_deployment() {
    log_warning "Initiating deployment rollback..."
    
    local current_env=$(get_current_deployment)
    local previous_env
    
    if [ "$current_env" = "blue" ]; then
        previous_env="green"
    else
        previous_env="blue"
    fi
    
    log_info "Rolling back from $current_env to $previous_env"
    
    # Switch traffic back to previous environment
    kubectl patch service tts-service \
        -p "{\"spec\":{\"selector\":{\"version\":\"$previous_env\"}}}" \
        -n "$NAMESPACE"
    
    # Verify rollback
    if run_health_checks "$previous_env"; then
        log_success "Rollback completed successfully"
    else
        log_error "Rollback verification failed"
        exit 1
    fi
}

update_monitoring() {
    log_info "Updating monitoring configuration..."
    
    # Reload Prometheus configuration
    if kubectl get pod -l app=prometheus -n monitoring &> /dev/null; then
        kubectl exec -n monitoring deployment/prometheus -- \
            curl -X POST http://localhost:9090/-/reload || true
    fi
    
    # Update Grafana dashboards
    if kubectl get pod -l app=grafana -n monitoring &> /dev/null; then
        log_info "Grafana dashboards will be updated automatically"
    fi
    
    log_success "Monitoring configuration updated"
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
            "$SLACK_WEBHOOK_URL" || true
    fi
}

# Main deployment function
main() {
    local image_tag="${1:-}"
    
    if [ -z "$image_tag" ]; then
        log_error "Usage: $0 <image_tag>"
        exit 1
    fi
    
    log_info "Starting deployment process..."
    log_info "Environment: $ENVIRONMENT"
    log_info "Namespace: $NAMESPACE"
    log_info "Image: $image_tag"
    
    # Check prerequisites
    check_prerequisites
    
    # Determine deployment environments
    local current_env=$(get_current_deployment)
    local target_env=$(get_target_deployment)
    
    log_info "Current environment: $current_env"
    log_info "Target environment: $target_env"
    
    # Send deployment start notification
    send_notification "warning" "🚀 Starting deployment to $ENVIRONMENT environment (${current_env} → ${target_env})"
    
    # Deploy to target environment
    deploy_to_environment "$target_env" "$image_tag"
    
    # Run health checks
    if ! run_health_checks "$target_env"; then
        log_error "Health checks failed, aborting deployment"
        exit 1
    fi
    
    # Run smoke tests
    if ! run_smoke_tests "$target_env"; then
        log_error "Smoke tests failed, aborting deployment"
        exit 1
    fi
    
    # Switch traffic to new environment
    switch_traffic "$target_env"
    
    # Verify deployment
    if ! verify_deployment "$target_env"; then
        log_error "Deployment verification failed"
        exit 1
    fi
    
    # Update monitoring
    update_monitoring
    
    # Send success notification
    send_notification "success" "✅ Deployment to $ENVIRONMENT environment completed successfully (${current_env} → ${target_env})"
    
    log_success "Deployment completed successfully!"
    log_info "Active environment: $target_env"
    log_info "Previous environment: $current_env (available for rollback)"
}

# Script execution
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi

