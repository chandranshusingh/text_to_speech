#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Starts the TTS Storytelling FastAPI service.
.DESCRIPTION
    This script starts the TTS Storytelling FastAPI service on port 3004.
    It handles environment activation, dependency checking, and service startup.
.PARAMETER Port
    The port number to use for the FastAPI service. Default is 3004.
.EXAMPLE
    .\start_tts_service.ps1
    .\start_tts_service.ps1 -Port 5000
#>

param (
    [int]$Port = 3004
)

Write-Host "Starting TTS FastAPI Service on port $Port" -ForegroundColor Cyan

# Stop any existing FastAPI servers
Get-Process -Name python | 
    Where-Object {$_.CommandLine -like '*start_fastapi*'} | 
    Stop-Process -Force -ErrorAction SilentlyContinue
Write-Host "✓ Cleaned up any existing FastAPI processes" -ForegroundColor Green

# Check for FFmpeg binaries
if (Test-Path "./bin/ffmpeg.exe") {
    Write-Host "✓ FFmpeg binaries found" -ForegroundColor Green
} else {
    Write-Host "⚠️ FFmpeg binaries not found. Some audio processing features may not work." -ForegroundColor Yellow
}

# Activate virtual environment
if (Test-Path ".\venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Cyan
    & ".\venv\Scripts\Activate.ps1"
    Write-Host "✓ Virtual environment activated" -ForegroundColor Green
} else {
    Write-Host "Virtual environment not found. Using system Python." -ForegroundColor Yellow
}

# Check Python version
$pythonVersion = python --version
Write-Host "Python version: $pythonVersion" -ForegroundColor Cyan

# Start FastAPI service
Write-Host "Starting FastAPI service..." -ForegroundColor Cyan
cd web_interface
Start-Process -FilePath python -ArgumentList "start_fastapi.py $Port" -NoNewWindow
Write-Host "✓ FastAPI service started on port $Port" -ForegroundColor Green
Write-Host "  Access the web interface at: http://localhost:$Port" -ForegroundColor Green
Write-Host "  Access API documentation at: http://localhost:$Port/docs" -ForegroundColor Green

Write-Host "`nPress Ctrl+C to stop the service." -ForegroundColor Yellow

# Keep script running to make it easy to stop with Ctrl+C
try {
    while ($true) {
        Start-Sleep -Seconds 5
    }
} finally {
    # Cleanup on script exit
    Write-Host "`nStopping FastAPI service..." -ForegroundColor Cyan
    Get-Process -Name python | 
        Where-Object {$_.CommandLine -like '*start_fastapi*'} | 
        Stop-Process -Force -ErrorAction SilentlyContinue
    Write-Host "✓ FastAPI service stopped" -ForegroundColor Green
}