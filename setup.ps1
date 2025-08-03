# Setup script for TTS Storytelling project
param(
    [switch]$SkipVenv = $false,
    [switch]$Force = $false
)

Write-Host "Setting up TTS Storytelling project..." -ForegroundColor Cyan
$projectRoot = $PSScriptRoot

# Check Python version
try {
    $pythonVersion = python --version
    if ($pythonVersion -notmatch "Python 3\.(8|9|10)") {
        Write-Host "Warning: This project is designed for Python 3.8-3.10. You're using: $pythonVersion" -ForegroundColor Yellow
    } else {
        Write-Host "✓ Python version: $pythonVersion" -ForegroundColor Green
    }
} catch {
    Write-Host "✗ Python not found. Please install Python 3.8-3.10" -ForegroundColor Red
    exit 1
}

# Create virtual environment if it doesn't exist
if (-not $SkipVenv) {
    if (-not (Test-Path "$projectRoot\venv") -or $Force) {
        Write-Host "Creating virtual environment..." -ForegroundColor Cyan
        python -m venv venv
        Write-Host "✓ Virtual environment created" -ForegroundColor Green
    } else {
        Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
    }

    # Activate virtual environment
    Write-Host "Activating virtual environment..." -ForegroundColor Cyan
    & "$projectRoot\venv\Scripts\Activate.ps1"
    Write-Host "✓ Virtual environment activated" -ForegroundColor Green
}

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt
Write-Host "✓ Dependencies installed" -ForegroundColor Green

# Create necessary directories
Write-Host "Creating necessary directories..." -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path "media", "output", "media/tts_output", "web_interface/media/tts_output", "web_interface/output" | Out-Null
Write-Host "✓ Directories created" -ForegroundColor Green

# Verify FastAPI is working
Write-Host "Verifying FastAPI installation..." -ForegroundColor Cyan
$fastAPICheck = python -c "try: import fastapi; print('✓ FastAPI is installed'); except ImportError: print('✗ FastAPI not installed')"
Write-Host $fastAPICheck -ForegroundColor Green

# Success message
Write-Host "`nSetup complete! You can now run the TTS Storytelling application." -ForegroundColor Cyan
Write-Host "To start the FastAPI server, run: .\start_tts_service.ps1" -ForegroundColor Green
Write-Host "Then access the web interface at: http://localhost:3004" -ForegroundColor Green