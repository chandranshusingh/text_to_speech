#!/usr/bin/env pwsh
<#
.SYNOPSIS
    TTS Storytelling Application Startup Script (Simplified)
    
.DESCRIPTION
    Automatically starts the TTS application and web interface on port 3003.
    
.PARAMETER Port
    Port number for the web interface (default: 3003)
    
.PARAMETER Interface
    Web interface to start: 'django', 'fastapi', or 'both' (default: 'both')
#>

param(
    [int]$Port = 3003,
    [ValidateSet('django', 'fastapi', 'both')]
    [string]$Interface = 'both'
)

# Script configuration
$ProjectRoot = $PSScriptRoot
$LogFile = "$ProjectRoot\startup.log"
$PidFile = "$ProjectRoot\tts_services.pid"

# Color functions
function Write-Success { Write-Host "✅ $args" -ForegroundColor Green }
function Write-Error { Write-Host "❌ $args" -ForegroundColor Red }
function Write-Warning { Write-Host "⚠️  $args" -ForegroundColor Yellow }
function Write-Info { Write-Host "ℹ️  $args" -ForegroundColor Cyan }

# Logging function
function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $LogMessage = "[$Timestamp] [$Level] $Message"
    Add-Content -Path $LogFile -Value $LogMessage
    Write-Host $LogMessage
}

# Activate virtual environment with Python 3.10
function Activate-VirtualEnvironment {
    Write-Info "Activating virtual environment with Python 3.10..."
    try {
        # Check if virtual environment exists
        if (Test-Path "$ProjectRoot\venv\Scripts\Activate.ps1") {
            & "$ProjectRoot\venv\Scripts\Activate.ps1"
            Write-Success "Virtual environment activated successfully"
            return $true
        } else {
            Write-Warning "Virtual environment not found. Creating new one with Python 3.10..."
            Set-Location $ProjectRoot
            python -m venv venv
            & "$ProjectRoot\venv\Scripts\Activate.ps1"
            Write-Success "Virtual environment created and activated"
            return $true
        }
    } catch {
        Write-Error "Failed to activate virtual environment: $($_.Exception.Message)"
        return $false
    }
}

# Check Python installation and version
function Test-PythonInstallation {
    Write-Info "Checking Python installation and version..."
    try {
        $pythonVersion = python --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Python found: $pythonVersion"
            
            # Verify it's Python 3.10
            if ($pythonVersion -match "Python 3\.10") {
                Write-Success "✓ Python 3.10 detected"
                return $true
            } else {
                Write-Warning "⚠️ Warning: Not using Python 3.10. Current version: $pythonVersion"
                Write-Info "Continuing with current Python version..."
                return $true
            }
        } else {
            Write-Error "Python not found or not in PATH"
            return $false
        }
    } catch {
        Write-Error "Failed to check Python installation"
        return $false
    }
}

# Install dependencies
function Install-Dependencies {
    Write-Info "Installing/updating dependencies..."
    try {
        python -m pip install -r requirements.txt
        Write-Success "✓ Dependencies installed/updated"
        return $true
    } catch {
        Write-Error "Failed to install dependencies: $($_.Exception.Message)"
        return $false
    }
}

# Check required packages
function Test-RequiredPackages {
    Write-Info "Checking required packages..."
    $requiredPackages = @("fastapi", "uvicorn", "django", "numpy", "librosa", "soundfile")
    
    $missingPackages = @()
    foreach ($package in $requiredPackages) {
        try {
            python -c "import $package" 2>$null
            if ($LASTEXITCODE -eq 0) {
                Write-Success "✓ $package"
            } else {
                $missingPackages += $package
                Write-Warning "✗ $package"
            }
        } catch {
            $missingPackages += $package
            Write-Warning "✗ $package"
        }
    }
    
    if ($missingPackages.Count -gt 0) {
        Write-Warning "Missing packages: $($missingPackages -join ', ')"
        Write-Info "Installing missing packages..."
        try {
            python -m pip install $missingPackages
            Write-Success "All packages installed successfully"
        } catch {
            Write-Error "Failed to install packages"
            return $false
        }
    } else {
        Write-Success "All required packages are installed"
    }
    return $true
}

# Start Django interface
function Start-DjangoInterface {
    param([int]$Port)
    Write-Info "Starting Django web interface on port $Port..."
    
    try {
        Push-Location "$ProjectRoot\web_interface"
        $djangoProcess = Start-Process -FilePath "python" -ArgumentList "manage.py", "runserver", "0.0.0.0:$Port" -PassThru -WindowStyle Hidden
        Start-Sleep -Seconds 3
        
        if ($djangoProcess.HasExited) {
            Write-Error "Django server failed to start"
            return $null
        } else {
            Write-Success "Django server started (PID: $($djangoProcess.Id))"
            return $djangoProcess
        }
    } catch {
        Write-Error "Failed to start Django interface"
        return $null
    } finally {
        Pop-Location
    }
}

# Start FastAPI interface
function Start-FastAPIInterface {
    param([int]$Port)
    Write-Info "Starting FastAPI web interface on port $Port..."
    
    try {
        Push-Location "$ProjectRoot\web_interface"
        $fastapiProcess = Start-Process -FilePath "python" -ArgumentList "start_fastapi.py", $Port -PassThru -WindowStyle Hidden
        Start-Sleep -Seconds 3
        
        if ($fastapiProcess.HasExited) {
            Write-Error "FastAPI server failed to start"
            return $null
        } else {
            Write-Success "FastAPI server started (PID: $($fastapiProcess.Id))"
            return $fastapiProcess
        }
    } catch {
        Write-Error "Failed to start FastAPI interface"
        return $null
    } finally {
        Pop-Location
    }
}

# Save process IDs
function Save-ProcessIds {
    param([array]$Processes)
    try {
        $pids = $Processes | ForEach-Object { $_.Id }
        $pids -join "," | Out-File -FilePath $PidFile -Encoding UTF8
        Write-Success "Process IDs saved to $PidFile"
    } catch {
        Write-Warning "Failed to save process IDs"
    }
}

# Main execution
Write-Host "🚀 TTS Services Startup" -ForegroundColor Magenta
Write-Host "=" * 60 -ForegroundColor Gray
Write-Log "Starting TTS services startup script"

# Check if services are already running
if (Test-Path $PidFile) {
    $existingPids = Get-Content $PidFile
    Write-Warning "Found existing PID file. Checking if services are still running..."
    
    $running = $false
    foreach ($pid in $existingPids -split ",") {
        if (Get-Process -Id $pid -ErrorAction SilentlyContinue) {
            $running = $true
            Write-Warning "Service with PID $pid is still running"
        }
    }
    
    if ($running) {
        Write-Error "TTS services are already running. Please stop them first."
        Write-Info "To stop services, run: .\stop_tts_services.ps1"
        exit 1
    } else {
        Write-Info "Removing stale PID file"
        Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
    }
}

# Change to project root
Set-Location $ProjectRoot
Write-Info "Working directory: $ProjectRoot"

# Pre-flight checks
Write-Host "🔍 Pre-flight Checks" -ForegroundColor Yellow

# Activate virtual environment
if (-not (Activate-VirtualEnvironment)) {
    Write-Error "Virtual environment activation failed"
    exit 1
}

if (-not (Test-PythonInstallation)) {
    Write-Error "Python installation check failed"
    exit 1
}

if (-not (Install-Dependencies)) {
    Write-Error "Dependencies installation failed"
    exit 1
}

if (-not (Test-RequiredPackages)) {
    Write-Error "Required packages check failed"
    exit 1
}

Write-Success "All pre-flight checks passed"

# Start services
Write-Host "🚀 Starting Services" -ForegroundColor Yellow
$processes = @()

try {
    switch ($Interface) {
        "django" {
            $djangoProcess = Start-DjangoInterface -Port $Port
            if ($djangoProcess) {
                $processes += $djangoProcess
            } else {
                throw "Failed to start Django interface"
            }
        }
        "fastapi" {
            $fastapiProcess = Start-FastAPIInterface -Port $Port
            if ($fastapiProcess) {
                $processes += $fastapiProcess
            } else {
                throw "Failed to start FastAPI interface"
            }
        }
        "both" {
            # Start Django on specified port
            $djangoProcess = Start-DjangoInterface -Port $Port
            if ($djangoProcess) {
                $processes += $djangoProcess
            } else {
                throw "Failed to start Django interface"
            }
            
            # Start FastAPI on next port
            $fastapiPort = $Port + 1
            $fastapiProcess = Start-FastAPIInterface -Port $fastapiPort
            if ($fastapiProcess) {
                $processes += $fastapiProcess
            } else {
                throw "Failed to start FastAPI interface"
            }
        }
    }
    
    # Save process IDs
    Save-ProcessIds -Processes $processes
    
    # Wait for services to start
    Write-Info "Waiting for services to start..."
    Start-Sleep -Seconds 5
    
    # Display service information
    Write-Host "📊 Service Information" -ForegroundColor Yellow
    Write-Info "Process IDs: $($processes.Id -join ', ')"
    
    switch ($Interface) {
        "django" {
            Write-Success "Django web interface: http://localhost:$Port"
        }
        "fastapi" {
            Write-Success "FastAPI web interface: http://localhost:$Port"
        }
        "both" {
            Write-Success "Django web interface: http://localhost:$Port"
            Write-Success "FastAPI web interface: http://localhost:$($Port + 1)"
        }
    }
    
    Write-Info "API Documentation:"
    switch ($Interface) {
        "django" {
            Write-Info "  - Django REST API: http://localhost:$Port/api/"
        }
        "fastapi" {
            Write-Info "  - FastAPI Docs: http://localhost:$Port/docs"
            Write-Info "  - FastAPI ReDoc: http://localhost:$Port/redoc"
        }
        "both" {
            Write-Info "  - Django REST API: http://localhost:$Port/api/"
            Write-Info "  - FastAPI Docs: http://localhost:$($Port + 1)/docs"
            Write-Info "  - FastAPI ReDoc: http://localhost:$($Port + 1)/redoc"
        }
    }
    
    Write-Host "🎉 Services Started Successfully!" -ForegroundColor Green
    Write-Info "To stop services, run: .\stop_tts_services.ps1"
    Write-Info "Log file: $LogFile"
    
    # Keep script running to maintain processes
    Write-Info "Press Ctrl+C to stop all services..."
    try {
        while ($true) {
            # Check if processes are still running
            $allRunning = $true
            foreach ($process in $processes) {
                if ($process.HasExited) {
                    Write-Warning "Process $($process.Id) has exited"
                    $allRunning = $false
                }
            }
            
            if (-not $allRunning) {
                Write-Error "One or more services have stopped unexpectedly"
                break
            }
            
            Start-Sleep -Seconds 10
        }
    } catch {
        Write-Info "Received interrupt signal"
    }
    
} catch {
    Write-Error "Failed to start services: $($_.Exception.Message)"
    
    # Cleanup any started processes
    foreach ($process in $processes) {
        if (-not $process.HasExited) {
            Write-Info "Stopping process $($process.Id)..."
            Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
        }
    }
    
    if (Test-Path $PidFile) {
        Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
    }
    
    exit 1
} 