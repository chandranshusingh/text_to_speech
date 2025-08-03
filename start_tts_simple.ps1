#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Simple TTS Application Service Manager
    
.DESCRIPTION
    Intelligently manages TTS application services with health checks, 
    port management, and graceful service recovery. Supports both Django and 
    FastAPI web interfaces.
    
.PARAMETER Interface
    Web interface to start: 'django', 'fastapi', 'both' (default: 'both')
    
.PARAMETER Port
    Base port for services (default: 8000)
    
.PARAMETER HealthCheckInterval
    Interval in seconds for health checks (default: 30)
    
.EXAMPLE
    .\start_tts_simple.ps1 -Interface both -Port 8000
    
.EXAMPLE
    .\start_tts_simple.ps1 -Interface fastapi -Port 8001
#>

param(
    [ValidateSet('django', 'fastapi', 'both')]
    [string]$Interface = 'both',
    
    [int]$Port = 8000,
    
    [int]$HealthCheckInterval = 30
)

#region Configuration
$ScriptName = "TTS Simple Service Manager"
$Version = "1.0.0"
$ProjectRoot = $PSScriptRoot
$PidFile = "$ProjectRoot\tts_services.pid"
$LogFile = "$ProjectRoot\logs\tts_service_manager.log"

# Service configurations
$Services = @{
    'Django' = @{
        Name = 'Django Web Interface'
        Script = 'web_interface\start_django.py'
        Port = $Port
        HealthEndpoint = "http://localhost:$Port/api/"
        StartupTimeout = 30
    }
    'FastAPI' = @{
        Name = 'FastAPI Web Interface'
        Script = 'web_interface\start_fastapi.py'
        Port = $Port + 1
        HealthEndpoint = "http://localhost:$($Port + 1)/health"
        StartupTimeout = 30
    }
}

# Color scheme
$Colors = @{
    Info = 'Cyan'
    Success = 'Green'
    Warning = 'Yellow'
    Error = 'Red'
}
#endregion

#region Utility Functions
function Write-Log {
    param([string]$Message, [string]$Level = 'Info')
    
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"
    
    # Ensure log directory exists
    $logDir = Split-Path $LogFile -Parent
    if (-not (Test-Path $logDir)) {
        New-Item -ItemType Directory -Path $logDir -Force | Out-Null
    }
    
    # Write to log file
    Add-Content -Path $LogFile -Value $logMessage
    
    # Write to console
    $color = $Colors[$Level]
    Write-Host $Message -ForegroundColor $color
}

function Test-PortAvailable {
    param([int]$Port)
    
    try {
        $connection = New-Object System.Net.Sockets.TcpClient
        $connection.Connect("localhost", $Port)
        $connection.Close()
        return $false  # Port is in use
    } catch {
        return $true   # Port is available
    }
}

function Stop-ProcessByPort {
    param([int]$Port)
    
    try {
        $processes = netstat -ano | Select-String ":$Port\s" | ForEach-Object {
            $parts = ($_ -split '\s+')
            if ($parts.Count -ge 5) {
                $processId = $parts[4]  # PID
                # Only return numeric PIDs, not connection states
                if ($processId -match '^\d+$') {
                    $processId
                }
            }
        }
        
        foreach ($processId in $processes) {
            if ($processId -and $processId -ne "0") {
                Write-Log "Stopping process PID $processId on port $Port" -Level Warning
                try {
                    Stop-Process -Id $processId -Force -ErrorAction Stop
                    Start-Sleep -Seconds 2
                    Write-Log "Successfully stopped process on port $Port" -Level Success
                } catch {
                    $errorMsg = $_.Exception.Message
                    Write-Log ("Failed to stop process on port " + $Port + ": " + $errorMsg) -Level Error
                }
            }
        }
    } catch {
        $errorMsg = $_.Exception.Message
        Write-Log ("Error stopping processes on port " + $Port + ": " + $errorMsg) -Level Error
    }
}

function Test-ServiceHealth {
    param([string]$ServiceName, [string]$HealthEndpoint)
    
    if (-not $HealthEndpoint) {
        return $true
    }
    
    try {
        $response = Invoke-WebRequest -Uri $HealthEndpoint -Method GET -TimeoutSec 10 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            Write-Log "Health check passed for $ServiceName" -Level Success
            return $true
        } else {
            Write-Log "Health check failed for $ServiceName (Status: $($response.StatusCode))" -Level Warning
            return $false
        }
    } catch {
        $errorMsg = $_.Exception.Message
        Write-Log ("Health check failed for " + $ServiceName + ": " + $errorMsg) -Level Warning
        return $false
    }
}

function Wait-ForServiceStartup {
    param([string]$ServiceName, [string]$HealthEndpoint, [int]$Timeout)
    
    Write-Log "Waiting for $ServiceName to start up..." -Level Info
    $startTime = Get-Date
    $timeoutTime = $startTime.AddSeconds($Timeout)
    
    while ((Get-Date) -lt $timeoutTime) {
        if (Test-ServiceHealth -ServiceName $ServiceName -HealthEndpoint $HealthEndpoint) {
            Write-Log "$ServiceName started successfully" -Level Success
            return $true
        }
        Start-Sleep -Seconds 2
    }
    
    Write-Log "$ServiceName failed to start within timeout period" -Level Error
    return $false
}

function Start-Service {
    param([hashtable]$ServiceConfig)
    
    $serviceName = $ServiceConfig.Name
    $scriptPath = $ServiceConfig.Script
    $port = $ServiceConfig.Port
    $healthEndpoint = $ServiceConfig.HealthEndpoint
    $startupTimeout = $ServiceConfig.StartupTimeout
    
    Write-Log "Starting $serviceName on port $port..." -Level Info
    
    # Check port availability
    if (-not (Test-PortAvailable -Port $port)) {
        Write-Log "Port $port is in use, attempting to free it..." -Level Warning
        Stop-ProcessByPort -Port $port
        Start-Sleep -Seconds 3
    }
    
    # Start the service
    try {
        Push-Location $ProjectRoot
        
        $process = Start-Process -FilePath "python" -ArgumentList $scriptPath, $port -PassThru -WindowStyle Hidden -ErrorAction Stop
        
        # Wait for startup
        if (Wait-ForServiceStartup -ServiceName $serviceName -HealthEndpoint $healthEndpoint -Timeout $startupTimeout) {
            Write-Log "$serviceName started successfully (PID: $($process.Id))" -Level Success
            return $process
        } else {
            if (-not $process.HasExited) {
                Stop-Process -Id $process.Id -Force
            }
            Write-Log "Failed to start $serviceName" -Level Error
            return $null
        }
    } catch {
        $errorMsg = $_.Exception.Message
        Write-Log ("Error starting " + $serviceName + ": " + $errorMsg) -Level Error
        return $null
    } finally {
        Pop-Location
    }
}

function Save-ProcessIds {
    param([array]$Processes)
    
    try {
        $processIds = $Processes | ForEach-Object { $_.Id }
        $processIds -join "," | Out-File -FilePath $PidFile -Encoding UTF8
        Write-Log "Process IDs saved to $PidFile" -Level Info
    } catch {
        $errorMsg = $_.Exception.Message
        Write-Log ("Failed to save process IDs: " + $errorMsg) -Level Error
    }
}

function Show-ServiceStatus {
    param([array]$RunningServices)
    
    Write-Host "`n" -NoNewline
    Write-Host "=" * 60 -ForegroundColor Cyan
    Write-Host "TTS Application Service Status" -ForegroundColor Cyan
    Write-Host "=" * 60 -ForegroundColor Cyan
    
    foreach ($service in $RunningServices) {
        $status = if ($service.Process) { "Running" } else { "Failed" }
        $color = if ($service.Process) { "Green" } else { "Red" }
        $processId = if ($service.Process) { $service.Process.Id } else { "N/A" }
        $url = if ($service.Config.Port) { "http://localhost:$($service.Config.Port)" } else { "N/A" }
        
        Write-Host "$($service.Config.Name):" -ForegroundColor White
        Write-Host "  Status: $status" -ForegroundColor $color
        Write-Host "  PID: $processId" -ForegroundColor White
        Write-Host "  URL: $url" -ForegroundColor White
        Write-Host ""
    }
    
    Write-Host "Service URLs:" -ForegroundColor Yellow
    if ($Interface -eq 'django' -or $Interface -eq 'both') {
        Write-Host "  Django: http://localhost:$Port" -ForegroundColor Green
        Write-Host "  Django API: http://localhost:$Port/api/" -ForegroundColor Green
    }
    if ($Interface -eq 'fastapi' -or $Interface -eq 'both') {
        Write-Host "  FastAPI: http://localhost:$($Port + 1)" -ForegroundColor Green
        Write-Host "  FastAPI Docs: http://localhost:$($Port + 1)/docs" -ForegroundColor Green
    }
    
    Write-Host "`nPress Ctrl+C to stop all services" -ForegroundColor Cyan
    Write-Host "=" * 60 -ForegroundColor Cyan
}
#endregion

#region Main Execution
try {
    # Display startup banner
    Write-Host "`n" -NoNewline
    Write-Host "🚀 $ScriptName v$Version" -ForegroundColor Magenta
    Write-Host "=" * 60 -ForegroundColor Magenta
    Write-Host "Interface: $Interface" -ForegroundColor White
    Write-Host "Base Port: $Port" -ForegroundColor White
    Write-Host "Health Check Interval: $HealthCheckInterval seconds" -ForegroundColor White
    Write-Host "=" * 60 -ForegroundColor Magenta
    
    # Ensure virtual environment is activated
    Write-Log "Checking virtual environment..." -Level Info
    if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
        Write-Log "Virtual environment not found. Please run: python -m venv venv" -Level Error
        exit 1
    }
    
    # Activate virtual environment
    & "venv\Scripts\Activate.ps1"
    Write-Log "Virtual environment activated" -Level Success
    
    # Check and install dependencies
    Write-Log "Checking dependencies..." -Level Info
    try {
        # Suppress pip upgrade notices during dependency installation
        $env:PIP_DISABLE_PIP_VERSION_CHECK = "1"
        python -m pip install -r requirements.txt --quiet
        Write-Log "Dependencies checked and updated" -Level Success
    } catch {
        $errorMsg = $_.Exception.Message
        Write-Log ("Failed to install dependencies: " + $errorMsg) -Level Error
        exit 1
    } finally {
        # Re-enable pip version check after installation
        $env:PIP_DISABLE_PIP_VERSION_CHECK = $null
    }
    
    # Determine which services to start
    $servicesToStart = @()
    
    switch ($Interface) {
        'django' {
            $servicesToStart += 'Django'
        }
        'fastapi' {
            $servicesToStart += 'FastAPI'
        }
        'both' {
            $servicesToStart += 'Django', 'FastAPI'
        }
    }
    
    # Start services
    $runningServices = @()
    
    foreach ($serviceKey in $servicesToStart) {
        $serviceConfig = $Services[$serviceKey]
        $process = Start-Service -ServiceConfig $serviceConfig
        
        $runningServices += @{
            Config = $serviceConfig
            Process = $process
        }
    }
    
    # Save process IDs
    $processes = $runningServices | Where-Object { $_.Process } | ForEach-Object { $_.Process }
    if ($processes) {
        Save-ProcessIds -Processes $processes
    }
    
    # Show service status
    Show-ServiceStatus -RunningServices $runningServices
    
    # Wait for user interruption
    Write-Log "Services are running. Press Ctrl+C to stop all services." -Level Info
    
    # Add restart counters to prevent infinite restart loops
    $restartCounts = @{}
    foreach ($service in $runningServices) {
        $restartCounts[$service.Config.Name] = 0
    }
    $maxRestarts = 3
    
    try {
        while ($true) {
            Start-Sleep -Seconds 5  # Increased interval to reduce CPU usage
            
            # Check if any services have died
            foreach ($service in $runningServices) {
                if ($service.Process -and $service.Process.HasExited) {
                    $serviceName = $service.Config.Name
                    $restartCount = $restartCounts[$serviceName]
                    
                    if ($restartCount -lt $maxRestarts) {
                        Write-Log "$serviceName has stopped unexpectedly (restart $($restartCount + 1)/$maxRestarts)" -Level Warning
                        
                        # Wait a bit before restarting to avoid rapid cycling
                        Start-Sleep -Seconds 3
                        
                        # Attempt to restart
                        $newProcess = Start-Service -ServiceConfig $service.Config
                        if ($newProcess) {
                            $service.Process = $newProcess
                            $restartCounts[$serviceName] = $restartCount + 1
                            Write-Log "$serviceName restarted successfully" -Level Success
                        } else {
                            Write-Log "$serviceName failed to restart" -Level Error
                            $restartCounts[$serviceName] = $maxRestarts  # Stop trying
                        }
                    } else {
                        Write-Log "$serviceName has failed too many times ($maxRestarts). Giving up." -Level Error
                        $service.Process = $null  # Mark as failed
                    }
                }
            }
        }
    } catch {
        # User interrupted with Ctrl+C
        Write-Log "Shutting down services..." -Level Info
    }
    
} catch {
    $errorMsg = $_.Exception.Message
    Write-Log ("Critical error: " + $errorMsg) -Level Error
    exit 1
} finally {
    # Cleanup
    Write-Log "Stopping all services..." -Level Info
    
    # Stop all running processes
    foreach ($service in $runningServices) {
        if ($service.Process -and -not $service.Process.HasExited) {
            try {
                Stop-Process -Id $service.Process.Id -Force
                Write-Log "Stopped $($service.Config.Name)" -Level Info
                    } catch {
            $errorMsg = $_.Exception.Message
            Write-Log ("Failed to stop " + $service.Config.Name + ": " + $errorMsg) -Level Error
        }
        }
    }
    
    # Remove PID file
    if (Test-Path $PidFile) {
        Remove-Item $PidFile -Force
    }
    
    Write-Log "All services stopped. Goodbye!" -Level Success
}
#endregion 