#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Activate Virtual Environment for TTS Storytelling Application
    
.DESCRIPTION
    Activates the Python 3.10 virtual environment and installs dependencies.
    This script should be run before starting the TTS services.
#>

# Script configuration
$ProjectRoot = $PSScriptRoot
$VenvPath = "$ProjectRoot\venv"

Write-Host "🎙️ TTS Storytelling - Virtual Environment Activation" -ForegroundColor Magenta
Write-Host "=" * 60 -ForegroundColor Gray

# Change to project root
Set-Location $ProjectRoot
Write-Host "Working directory: $ProjectRoot" -ForegroundColor Cyan

# Check if virtual environment exists
if (Test-Path "$VenvPath\Scripts\Activate.ps1") {
    Write-Host "✓ Virtual environment found" -ForegroundColor Green
} else {
    Write-Host "Creating virtual environment with Python 3.10..." -ForegroundColor Yellow
    try {
        python -m venv venv
        Write-Host "✓ Virtual environment created successfully" -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to create virtual environment: $($_.Exception.Message)" -ForegroundColor Red
        exit 1
    }
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
try {
    & "$VenvPath\Scripts\Activate.ps1"
    Write-Host "✓ Virtual environment activated successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to activate virtual environment: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Cyan
try {
    $pythonVersion = python --version
    Write-Host "Python version: $pythonVersion" -ForegroundColor Green
    
    # Verify it's Python 3.10
    if ($pythonVersion -match "Python 3\.10") {
        Write-Host "✓ Python 3.10 detected" -ForegroundColor Green
    } else {
        Write-Host "⚠️ Warning: Not using Python 3.10. Current version: $pythonVersion" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Failed to check Python version" -ForegroundColor Red
    exit 1
}

# Install dependencies
Write-Host "Installing/updating dependencies..." -ForegroundColor Cyan
try {
    python -m pip install -r requirements.txt
    Write-Host "✓ Dependencies installed/updated successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install dependencies: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Test core functionality
Write-Host "Testing core functionality..." -ForegroundColor Cyan
try {
    $testResult = python -c "from src.tts_storytelling.core.tts_engine import AdvancedTTSEngine; print('✓ TTS Engine imported successfully')" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Core functionality test passed" -ForegroundColor Green
    } else {
        Write-Host "⚠️ Core functionality test failed: $testResult" -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠️ Core functionality test failed: $($_.Exception.Message)" -ForegroundColor Yellow
}

Write-Host "🎉 Virtual Environment Setup Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. To start TTS services: .\start_tts_services.ps1" -ForegroundColor White
Write-Host "2. To start simple services: .\start_tts_services_simple.ps1" -ForegroundColor White
Write-Host "3. To run tests: python tests\run_all_tests.py" -ForegroundColor White
Write-Host "4. To deactivate: deactivate" -ForegroundColor White
Write-Host ""
Write-Host "Virtual environment is now active and ready to use!" -ForegroundColor Green 