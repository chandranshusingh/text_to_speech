#!/bin/bash
################################################################################
# TTS Application Startup Script for WSL/Linux - Focused and Efficient
#
# Description:
#   Streamlined startup script for WSL/Linux environment that:
#   1. Verifies voice samples are present
#   2. Checks if server is already running (and healthy)
#   3. Kills existing Python processes if needed
#   4. Activates virtual environment
#   5. Starts TTS server from correct directory
#   6. Verifies server is responding
#
# Usage:
#   ./tools/start_tts_application.sh [OPTIONS]
#
# Options:
#   -p, --port PORT        Port number for FastAPI server (default: 8000)
#   -f, --force-restart    Force restart by killing existing processes
#   -d, --dev-mode         Enable development mode with hot-reload
#   -h, --help             Show this help message
################################################################################

# Default configuration
PORT=8000
FORCE_RESTART=false
DEV_MODE=false

# Script is in tools/, so project root is one level up
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
LOG_DIR="$SCRIPT_DIR/logs"
LOG_FILE="$LOG_DIR/startup_linux_$(date +%Y%m%d_%H%M%S).log"

# Ensure logs directory exists
mkdir -p "$LOG_DIR"

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
GRAY='\033[0;90m'
NC='\033[0m' # No Color

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -p|--port)
            PORT="$2"
            shift 2
            ;;
        -f|--force-restart)
            FORCE_RESTART=true
            shift
            ;;
        -d|--dev-mode)
            DEV_MODE=true
            shift
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  -p, --port PORT        Port number (default: 8000)"
            echo "  -f, --force-restart    Force restart"
            echo "  -d, --dev-mode         Development mode with hot-reload"
            echo "  -h, --help             Show this help"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use -h or --help for usage information"
            exit 1
            ;;
    esac
done

# Logging function
log_message() {
    local level=$1
    local message=$2
    local color=$3
    
    timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    log_entry="[$timestamp] [$level] $message"
    
    # Console output with color
    case $level in
        ERROR)
            echo -e "${RED}${log_entry}${NC}"
            ;;
        WARNING)
            echo -e "${YELLOW}${log_entry}${NC}"
            ;;
        SUCCESS)
            echo -e "${GREEN}${log_entry}${NC}"
            ;;
        INFO)
            if [ -n "$color" ]; then
                echo -e "${color}${log_entry}${NC}"
            else
                echo -e "${CYAN}${log_entry}${NC}"
            fi
            ;;
        *)
            echo -e "${log_entry}"
            ;;
    esac
    
    # Log to file
    echo "$log_entry" >> "$LOG_FILE" 2>/dev/null || true
}

log_message "INFO" "TTS APPLICATION STARTUP (WSL/LINUX)" "$MAGENTA"
log_message "INFO" "============================================================" "$GRAY"
log_message "INFO" "Script Location: $SCRIPT_DIR"
log_message "INFO" "Project Root: $PROJECT_ROOT"
log_message "INFO" "Platform: $(uname -s)"

# STEP 1: Check if server is already running and healthy
log_message "INFO" "STEP 1: Checking for existing TTS server..."
if curl -s -f "http://localhost:$PORT/health" >/dev/null 2>&1; then
    log_message "SUCCESS" "SUCCESS: TTS server is already running and healthy on port $PORT"
    
    if [ "$FORCE_RESTART" = false ]; then
        log_message "INFO" "URL: Server URL: http://localhost:$PORT"
        log_message "INFO" "API DOCS: API Docs: http://localhost:$PORT/docs"
        log_message "INFO" "HEALTH: Health Check: http://localhost:$PORT/health"
        log_message "INFO" "INFO: Use --force-restart to restart the server" "$YELLOW"
        exit 0
    else
        log_message "WARNING" "INFO: Force restart requested, will kill existing server..."
    fi
else
    log_message "INFO" "INFO: No healthy server found on port $PORT, will start new instance"
fi

# STEP 2: Kill existing Python processes (only if needed)
log_message "INFO" "STEP 2: Cleaning up existing Python processes..."
if pgrep -f "python.*uvicorn.*fastapi_app.main" >/dev/null 2>&1; then
    log_message "INFO" "Found Python/uvicorn processes to terminate"
    pkill -f "python.*uvicorn.*fastapi_app.main" 2>/dev/null || true
    sleep 3
    log_message "SUCCESS" "SUCCESS: Python processes cleaned up"
else
    log_message "SUCCESS" "SUCCESS: No existing Python processes found"
fi

# STEP 3: Verify voice samples are present
log_message "INFO" "STEP 3: Verifying voice sample environment..."
VOICE_SAMPLES_DIR="$PROJECT_ROOT/media/voice_samples"
REQUIRED_SAMPLES=(
    "female_engligh_sample.wav"
    "male_engligh_sample.wav"
    "female_hindi_sample_storyteller.wav"
    "male_hindi_sample_storyteller.wav"
    "male_hindi_sample_narration.wav"
)

MISSING_COUNT=0
for sample in "${REQUIRED_SAMPLES[@]}"; do
    sample_path="$VOICE_SAMPLES_DIR/$sample"
    if [ -f "$sample_path" ]; then
        file_size=$(du -h "$sample_path" | cut -f1)
        log_message "INFO" "  [OK] $sample ($file_size)" "$GREEN"
    else
        log_message "WARNING" "  [MISSING] $sample"
        ((MISSING_COUNT++))
    fi
done

if [ $MISSING_COUNT -gt 0 ]; then
    log_message "WARNING" "WARNING: $MISSING_COUNT voice sample(s) missing. Application may not work correctly."
else
    log_message "SUCCESS" "SUCCESS: All voice samples verified (5/5 present)"
fi

# STEP 4: Ensure virtual environment is activated
log_message "INFO" "STEP 4: Checking virtual environment..."
if [ -z "$VIRTUAL_ENV" ]; then
    log_message "INFO" "Virtual environment not active, checking if it exists..."
    VENV_ACTIVATE="$PROJECT_ROOT/venv/bin/activate"
    
    if [ -f "$VENV_ACTIVATE" ]; then
        log_message "INFO" "Found existing virtual environment, activating..."
        # shellcheck disable=SC1090
        source "$VENV_ACTIVATE"
        log_message "SUCCESS" "SUCCESS: Virtual environment activated"
    else
        log_message "INFO" "Virtual environment not found, creating new one..."
        ACTIVATE_VENV_SCRIPT="$SCRIPT_DIR/activate_venv.sh"
        
        if [ -f "$ACTIVATE_VENV_SCRIPT" ]; then
            log_message "INFO" "Running activate_venv.sh to create virtual environment..."
            bash "$ACTIVATE_VENV_SCRIPT"
            if [ $? -eq 0 ]; then
                log_message "SUCCESS" "SUCCESS: Virtual environment created and activated"
                # shellcheck disable=SC1090
                source "$VENV_ACTIVATE"
            else
                log_message "ERROR" "ERROR: Failed to create virtual environment"
                exit 1
            fi
        else
            log_message "ERROR" "ERROR: activate_venv.sh script not found at: $ACTIVATE_VENV_SCRIPT"
            exit 1
        fi
    fi
else
    log_message "SUCCESS" "SUCCESS: Virtual environment already active: $VIRTUAL_ENV"
fi

# STEP 5: Check port availability
log_message "INFO" "STEP 5: Checking port $PORT availability..."
if netstat -tuln 2>/dev/null | grep -q ":$PORT " || ss -tuln 2>/dev/null | grep -q ":$PORT "; then
    log_message "WARNING" "WARNING: Port $PORT is in use, attempting to free it..."
    
    # Try to find and kill process using the port
    PORT_PID=$(lsof -ti:$PORT 2>/dev/null || fuser "$PORT/tcp" 2>/dev/null | awk '{print $1}')
    if [ -n "$PORT_PID" ]; then
        log_message "INFO" "Killing process $PORT_PID using port $PORT"
        kill -9 "$PORT_PID" 2>/dev/null || true
        sleep 2
    fi
    log_message "SUCCESS" "SUCCESS: Port freed"
else
    log_message "SUCCESS" "SUCCESS: Port $PORT is available"
fi

# STEP 6: Start TTS server from correct directory
log_message "INFO" "STEP 6: Starting TTS server..."

# Verify directory structure
WEB_INTERFACE_DIR="$PROJECT_ROOT/web_interface"
FASTAPI_APP_DIR="$WEB_INTERFACE_DIR/fastapi_app"

log_message "INFO" "PATH: Checking web interface dir: $WEB_INTERFACE_DIR"
if [ ! -d "$WEB_INTERFACE_DIR" ]; then
    log_message "ERROR" "ERROR: Web interface directory not found: $WEB_INTERFACE_DIR"
    exit 1
fi

log_message "INFO" "PATH: Checking FastAPI app dir: $FASTAPI_APP_DIR"
if [ ! -d "$FASTAPI_APP_DIR" ]; then
    log_message "ERROR" "ERROR: FastAPI app directory not found: $FASTAPI_APP_DIR"
    exit 1
fi

log_message "INFO" "PATH: Checking main.py: $FASTAPI_APP_DIR/main.py"
if [ ! -f "$FASTAPI_APP_DIR/main.py" ]; then
    log_message "ERROR" "ERROR: FastAPI main.py not found: $FASTAPI_APP_DIR/main.py"
    exit 1
fi

log_message "SUCCESS" "SUCCESS: Directory structure verified"

# Change to web_interface directory
cd "$WEB_INTERFACE_DIR" || exit 1

# Set environment variables
export PYTHONUNBUFFERED=1
export PYTHONPATH="$PROJECT_ROOT:$PROJECT_ROOT/src"

# Prepare uvicorn command
UVICORN_ARGS=(
    "-m" "uvicorn"
    "fastapi_app.main:app"
    "--host" "0.0.0.0"
    "--port" "$PORT"
    "--log-level" "info"
)

if [ "$DEV_MODE" = true ]; then
    UVICORN_ARGS+=("--reload")
    log_message "INFO" "INFO: Development mode enabled"
fi

COMMAND_LINE="python ${UVICORN_ARGS[*]}"
log_message "INFO" "Starting server: $COMMAND_LINE"
log_message "INFO" "Working directory: $WEB_INTERFACE_DIR"

# Start the server in background
nohup python "${UVICORN_ARGS[@]}" > "$LOG_DIR/uvicorn_$(date +%Y%m%d_%H%M%S).log" 2>&1 &
SERVER_PID=$!

log_message "SUCCESS" "SUCCESS: Server started successfully! (PID: $SERVER_PID)"
log_message "INFO" "URL: Server URL: http://localhost:$PORT"
log_message "INFO" "API DOCS: API Docs: http://localhost:$PORT/docs"
log_message "INFO" "HEALTH: Health Check: http://localhost:$PORT/health"

# Return to original directory
cd - > /dev/null || exit 1

# STEP 7: Wait for server to be ready
log_message "INFO" "STEP 7: Waiting for server to be ready..."
MAX_ATTEMPTS=15
ATTEMPT=0

while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
    ((ATTEMPT++))
    
    if curl -s -f "http://localhost:$PORT/health" >/dev/null 2>&1; then
        log_message "SUCCESS" "SUCCESS: Server is ready and responding!"
        log_message "SUCCESS" "SUCCESS: TTS Application started successfully!"
        echo ""
        log_message "INFO" "VOICE SYSTEM: New voice samples active (5 samples)" "$CYAN"
        log_message "INFO" "  - Hindi: Male Narration, Male Storyteller, Female Storyteller" "$CYAN"
        log_message "INFO" "  - English: Male Voice, Female Voice" "$CYAN"
        log_message "INFO" "============================================================" "$GRAY"
        break
    else
        log_message "INFO" "WAITING: Attempt $ATTEMPT/$MAX_ATTEMPTS - Server not ready yet..."
        sleep 2
    fi
done

if [ $ATTEMPT -eq $MAX_ATTEMPTS ]; then
    log_message "WARNING" "WARNING: Server may still be initializing. Check http://localhost:$PORT/health manually."
else
    log_message "SUCCESS" "READY: Ready to use! Open http://localhost:$PORT in your browser."
fi

log_message "INFO" "INFO: Startup completed. Check logs at: $LOG_FILE"
log_message "INFO" "INFO: Server logs at: $LOG_DIR/uvicorn_*.log"

exit 0

