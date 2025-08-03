#!/usr/bin/env pwsh

param(
    [int]$Port = 3003,
    [string]$Interface = 'both'
)

Write-Host "Starting TTS Services on port $Port" -ForegroundColor Green

# Check if services are already running
$PidFile = "tts_services.pid"
if (Test-Path $PidFile) {
    Write-Host "Services may already be running. Check PID file: $PidFile" -ForegroundColor Yellow
}

# Change to project root
Set-Location $PSScriptRoot

# Activate virtual environment with Python 3.10
Write-Host "Activating virtual environment with Python 3.10..." -ForegroundColor Cyan
try {
    # Check if virtual environment exists
    if (Test-Path "venv\Scripts\Activate.ps1") {
        & "venv\Scripts\Activate.ps1"
        Write-Host "Virtual environment activated successfully" -ForegroundColor Green
    } else {
        Write-Host "Virtual environment not found. Creating new one with Python 3.10..." -ForegroundColor Yellow
        python -m venv venv
        & "venv\Scripts\Activate.ps1"
        Write-Host "Virtual environment created and activated" -ForegroundColor Green
    }
} catch {
    Write-Host "Failed to activate virtual environment: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Check Python version in virtual environment
Write-Host "Checking Python version in virtual environment..." -ForegroundColor Cyan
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
    Write-Host "Failed to check Python version" -ForegroundColor Red
    exit 1
}

# Install dependencies if needed
Write-Host "Checking and installing dependencies..." -ForegroundColor Cyan
try {
    python -m pip install -r requirements.txt
    Write-Host "✓ Dependencies installed/updated" -ForegroundColor Green
} catch {
    Write-Host "Failed to install dependencies: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Check if web_interface directory exists
if (-not (Test-Path "web_interface")) {
    Write-Host "Error: web_interface directory not found" -ForegroundColor Red
    exit 1
}

# Start services
Write-Host "Starting services..." -ForegroundColor Yellow

$processes = @()

if ($Interface -eq 'django' -or $Interface -eq 'both') {
    Write-Host "Starting Django on port $Port..." -ForegroundColor Cyan
    Push-Location "web_interface"
    try {
        $djangoProcess = Start-Process -FilePath "python" -ArgumentList "manage.py", "runserver", "0.0.0.0:$Port" -PassThru -WindowStyle Hidden
        Start-Sleep -Seconds 3
        if ($djangoProcess.HasExited) {
            Write-Host "Django failed to start" -ForegroundColor Red
        } else {
            $processes += $djangoProcess
            Write-Host "Django started with PID: $($djangoProcess.Id)" -ForegroundColor Green
        }
    } catch {
        Write-Host "Error starting Django: $($_.Exception.Message)" -ForegroundColor Red
    }
    Pop-Location
}

if ($Interface -eq 'fastapi' -or $Interface -eq 'both') {
    $fastapiPort = if ($Interface -eq 'both') { $Port + 1 } else { $Port }
    Write-Host "Starting FastAPI on port $fastapiPort..." -ForegroundColor Cyan
    Push-Location "web_interface"
    try {
        # Use the main FastAPI app with port parameter
        $fastapiProcess = Start-Process -FilePath "python" -ArgumentList "start_fastapi.py", $fastapiPort -PassThru -WindowStyle Hidden
        Start-Sleep -Seconds 3
        if ($fastapiProcess.HasExited) {
            Write-Host "FastAPI failed to start" -ForegroundColor Red
        } else {
            $processes += $fastapiProcess
            Write-Host "FastAPI started with PID: $($fastapiProcess.Id)" -ForegroundColor Green
        }
    } catch {
        Write-Host "Error starting FastAPI: $($_.Exception.Message)" -ForegroundColor Red
    }
    Pop-Location
}

# Save PIDs if we have any processes
if ($processes.Count -gt 0) {
    $pids = $processes | ForEach-Object { $_.Id }
    $pids -join "," | Out-File -FilePath $PidFile -Encoding UTF8
    Write-Host "Process IDs saved to $PidFile" -ForegroundColor Green
}

Write-Host "Waiting for services to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Display URLs
Write-Host "Service URLs:" -ForegroundColor Yellow
if ($Interface -eq 'django' -or $Interface -eq 'both') {
    Write-Host "  Django: http://localhost:$Port" -ForegroundColor Green
    Write-Host "  Django API: http://localhost:$Port/api/" -ForegroundColor Green
}
if ($Interface -eq 'fastapi' -or $Interface -eq 'both') {
    $fastapiPort = if ($Interface -eq 'both') { $Port + 1 } else { $Port }
    Write-Host "  FastAPI: http://localhost:$fastapiPort" -ForegroundColor Green
    Write-Host "  FastAPI Docs: http://localhost:$fastapiPort/docs" -ForegroundColor Green
}

Write-Host "Services started successfully!" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop services" -ForegroundColor Cyan

# Keep running
try {
    while ($true) {
        Start-Sleep -Seconds 10
    }
} catch {
    Write-Host "Stopping services..." -ForegroundColor Yellow
    foreach ($process in $processes) {
        if (-not $process.HasExited) {
            Stop-Process -Id $process.Id -Force
        }
    }
    if (Test-Path $PidFile) {
        Remove-Item $PidFile -Force
    }
    Write-Host "Services stopped" -ForegroundColor Green
} 