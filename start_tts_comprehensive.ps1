#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Comprehensive TTS Application Service Manager
    
.DESCRIPTION
    Intelligently manages all TTS application services with health checks, 
    port management, and graceful service recovery. Supports both Django and 
    FastAPI web interfaces with automatic service discovery and recovery.
    
.PARAMETER Interface
    Web interface to start: 'django', 'fastapi', 'both', or 'all' (default: 'both')
    
.PARAMETER Port
    Base port for services (default: 8000)
    
.PARAMETER HealthCheckInterval
    Interval in seconds for health checks (default: 30)
    
.PARAMETER MaxRetries
    Maximum retry attempts for failed services (default: 3)
    
.PARAMETER LogLevel
    Logging level: 'Info', 'Warning', 'Error', 'Debug' (default: 'Info')
    
.EXAMPLE
    .\start_tts_comprehensive.ps1 -Interface both -Port 8000
    
.EXAMPLE
    .\start_tts_comprehensive.ps1 -Interface fastapi -Port 8001 -HealthCheckInterval 15
#>

param(
    [ValidateSet('django', 'fastapi', 'both', 'all')]
    [string]$Interface = 'both',
    
    [int]$Port = 8000,
    
    [int]$HealthCheckInterval = 30,
    
    [int]$MaxRetries = 3,
    
    [ValidateSet('Info', 'Warning', 'Error', 'Debug')]
    [string]$LogLevel = 'Info'
)

#region Configuration and Constants
$ScriptName = "TTS Comprehensive Service Manager"
$Version = "2.0.0"
$ProjectRoot = $PSScriptRoot
$PidFile = "$ProjectRoot\tts_services.pid"
$LogFile = "$ProjectRoot\logs\tts_service_manager.log"
$ConfigFile = "$ProjectRoot\config\service_config.json"

# Service configurations
$Services = @{
    'Django' = @{
        Name = 'Django Web Interface'
        Script = 'web_interface\start_django.py'
        Port = $Port
        HealthEndpoint = "http://localhost:$Port/api/"
        ProcessPattern = 'python.*manage.py.*runserver'
        StartupTimeout = 30
        MaxRetries = $MaxRetries
    }
    'FastAPI' = @{
        Name = 'FastAPI Web Interface'
        Script = 'web_interface\start_fastapi.py'
        Port = $Port + 1
        HealthEndpoint = "http://localhost:$($Port + 1)/health"
        ProcessPattern = 'python.*start_fastapi.py'
        StartupTimeout = 30
        MaxRetries = $MaxRetries
    }
    'CoreTTS' = @{
        Name = 'Core TTS Application'
        Script = 'main.py'
        Port = $null
        HealthEndpoint = $null
        ProcessPattern = 'python.*main.py'
        StartupTimeout = 15
        MaxRetries = $MaxRetries
    }
}

# Color scheme for output
$Colors = @{
    Info = 'Cyan'
    Success = 'Green'
    Warning = 'Yellow'
    Error = 'Red'
    Debug = 'Magenta'
}
#endregion

#region Utility Functions
function Write-Log {
    param(
        [string]$Message,
        [string]$Level = 'Info',
        [switch]$NoConsole
    )
    
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"
    
    # Ensure log directory exists
    $logDir = Split-Path $LogFile -Parent
    if (-not (Test-Path $logDir)) {
        New-Item -ItemType Directory -Path $logDir -Force | Out-Null
    }
    
    # Write to log file
    Add-Content -Path $LogFile -Value $logMessage
    
    # Write to console if not suppressed
    if (-not $NoConsole) {
        $color = $Colors[$Level]
        Write-Host $Message -ForegroundColor $color
    }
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

function Get-ProcessByPort {
    param([int]$Port)
    
    try {
        $processes = netstat -ano | Select-String ":$Port\s" | ForEach-Object {
            $parts = ($_ -split '\s+')
            if ($parts.Count -ge 5) {
                $pid = $parts[4]
                Get-Process -Id $pid -ErrorAction SilentlyContinue
            }
        }
        return $processes | Where-Object { $_ -ne $null }
    } catch {
        return $null
    }
}

function Stop-ProcessByPort {
    param([int]$Port)
    
    $processes = Get-ProcessByPort -Port $Port
    if ($processes) {
        foreach ($process in $processes) {
            Write-Log "Stopping process $($process.Name) (PID: $($process.Id)) on port $Port" -Level Warning
            try {
                Stop-Process -Id $process.Id -Force -ErrorAction Stop
                Start-Sleep -Seconds 2
                Write-Log "Successfully stopped process on port $Port" -Level Success
            } catch {
                Write-Log "Failed to stop process on port $Port: $($_.Exception.Message)" -Level Error
            }
        }
    }
}

function Test-ServiceHealth {
    param(
        [string]$ServiceName,
        [string]$HealthEndpoint
    )
    
    if (-not $HealthEndpoint) {
        return $true  # No health endpoint defined
    }
    
    try {
        $response = Invoke-WebRequest -Uri $HealthEndpoint -Method GET -TimeoutSec 10 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            Write-Log "Health check passed for $ServiceName" -Level Debug
            return $true
        } else {
            Write-Log "Health check failed for $ServiceName (Status: $($response.StatusCode))" -Level Warning
            return $false
        }
    } catch {
        Write-Log "Health check failed for $ServiceName: $($_.Exception.Message)" -Level Warning
        return $false
    }
}

function Wait-ForServiceStartup {
    param(
        [string]$ServiceName,
        [string]$HealthEndpoint,
        [int]$Timeout
    )
    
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
    param(
        [hashtable]$ServiceConfig,
        [int]$RetryCount = 0
    )
    
    $serviceName = $ServiceConfig.Name
    $scriptPath = $ServiceConfig.Script
    $port = $ServiceConfig.Port
    $healthEndpoint = $ServiceConfig.HealthEndpoint
    $processPattern = $ServiceConfig.ProcessPattern
    $startupTimeout = $ServiceConfig.StartupTimeout
    $maxRetries = $ServiceConfig.MaxRetries
    
    Write-Log "Starting $serviceName..." -Level Info
    
    # Check if service is already running
    $existingProcesses = Get-Process | Where-Object { 
        $_.ProcessName -eq 'python'
    } | Where-Object {
        try {
            $cmdLine = (Get-WmiObject Win32_Process -Filter "ProcessId = $($_.Id)").CommandLine
            $cmdLine -like "*$processPattern*"
        } catch {
            $false
        }
    }
    
    if ($existingProcesses) {
        Write-Log "$serviceName is already running (PID: $($existingProcesses.Id))" -Level Warning
        
        # Test health of existing service
        if (Test-ServiceHealth -ServiceName $serviceName -HealthEndpoint $healthEndpoint) {
            Write-Log "$serviceName is healthy and running" -Level Success
            return $existingProcesses
        } else {
            Write-Log "$serviceName is running but unhealthy, restarting..." -Level Warning
            Stop-Process -Id $existingProcesses.Id -Force
            Start-Sleep -Seconds 3
        }
    }
    
    # Check port availability
    if ($port -and -not (Test-PortAvailable -Port $port)) {
        Write-Log "Port $port is in use, attempting to free it..." -Level Warning
        Stop-ProcessByPort -Port $port
        Start-Sleep -Seconds 2
    }
    
    # Start the service
    try {
        Push-Location $ProjectRoot
        
        $arguments = @()
        if ($port) {
            $arguments += $port
        }
        
        $process = Start-Process -FilePath "python" -ArgumentList $scriptPath, $arguments -PassThru -WindowStyle Hidden -ErrorAction Stop
        
        # Wait for startup
        if (Wait-ForServiceStartup -ServiceName $serviceName -HealthEndpoint $healthEndpoint -Timeout $startupTimeout) {
            Write-Log "$serviceName started successfully (PID: $($process.Id))" -Level Success
            return $process
        } else {
            if (-not $process.HasExited) {
                Stop-Process -Id $process.Id -Force
            }
            
            if ($RetryCount -lt $maxRetries) {
                Write-Log "Retrying $serviceName startup (Attempt $($RetryCount + 1)/$maxRetries)..." -Level Warning
                Start-Sleep -Seconds 5
                return Start-Service -ServiceConfig $ServiceConfig -RetryCount ($RetryCount + 1)
            } else {
                Write-Log "Failed to start $serviceName after $maxRetries attempts" -Level Error
                return $null
            }
        }
    } catch {
        Write-Log "Error starting $serviceName: $($_.Exception.Message)" -Level Error
        
        if ($RetryCount -lt $maxRetries) {
            Write-Log "Retrying $serviceName startup (Attempt $($RetryCount + 1)/$maxRetries)..." -Level Warning
            Start-Sleep -Seconds 5
            return Start-Service -ServiceConfig $ServiceConfig -RetryCount ($RetryCount + 1)
        } else {
            return $null
        }
    } finally {
        Pop-Location
    }
}

function Save-ProcessIds {
    param([array]$Processes)
    
    try {
        $pids = $Processes | ForEach-Object { $_.Id }
        $pids -join "," | Out-File -FilePath $PidFile -Encoding UTF8
        Write-Log "Process IDs saved to $PidFile" -Level Info
    } catch {
        Write-Log "Failed to save process IDs: $($_.Exception.Message)" -Level Error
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
        $pid = if ($service.Process) { $service.Process.Id } else { "N/A" }
        $url = if ($service.Config.Port) { "http://localhost:$($service.Config.Port)" } else { "N/A" }
        
        Write-Host "$($service.Config.Name):" -ForegroundColor White
        Write-Host "  Status: $status" -ForegroundColor $color
        Write-Host "  PID: $pid" -ForegroundColor White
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

function Start-HealthMonitoring {
    param([array]$RunningServices)
    
    Write-Log "Starting health monitoring..." -Level Info
    
    while ($true) {
        $allHealthy = $true
        
        foreach ($service in $RunningServices) {
            if ($service.Process -and -not $service.Process.HasExited) {
                if (-not (Test-ServiceHealth -ServiceName $service.Config.Name -HealthEndpoint $service.Config.HealthEndpoint)) {
                    Write-Log "$($service.Config.Name) is unhealthy, attempting restart..." -Level Warning
                    
                    # Stop the unhealthy service
                    Stop-Process -Id $service.Process.Id -Force
                    Start-Sleep -Seconds 3
                    
                    # Restart the service
                    $newProcess = Start-Service -ServiceConfig $service.Config
                    if ($newProcess) {
                        $service.Process = $newProcess
                        Write-Log "$($service.Config.Name) restarted successfully" -Level Success
                    } else {
                        $allHealthy = $false
                        Write-Log "$($service.Config.Name) failed to restart" -Level Error
                    }
                }
            } else {
                $allHealthy = $false
                Write-Log "$($service.Config.Name) process has exited, attempting restart..." -Level Warning
                
                $newProcess = Start-Service -ServiceConfig $service.Config
                if ($newProcess) {
                    $service.Process = $newProcess
                    Write-Log "$($service.Config.Name) restarted successfully" -Level Success
                } else {
                    Write-Log "$($service.Config.Name) failed to restart" -Level Error
                }
            }
        }
        
        if ($allHealthy) {
            Write-Log "All services are healthy" -Level Debug
        }
        
        Start-Sleep -Seconds $HealthCheckInterval
    }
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
    Write-Host "Max Retries: $MaxRetries" -ForegroundColor White
    Write-Host "Log Level: $LogLevel" -ForegroundColor White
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
        python -m pip install -r requirements.txt --quiet
        Write-Log "Dependencies checked and updated" -Level Success
    } catch {
        Write-Log "Failed to install dependencies: $($_.Exception.Message)" -Level Error
        exit 1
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
        'all' {
            $servicesToStart += 'Django', 'FastAPI', 'CoreTTS'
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
    
    # Start health monitoring in background
    $monitoringJob = Start-Job -ScriptBlock {
        param($RunningServices, $HealthCheckInterval, $Services)
        
        while ($true) {
            $allHealthy = $true
            
            foreach ($service in $RunningServices) {
                if ($service.Process -and -not $service.Process.HasExited) {
                    if (-not (Test-ServiceHealth -ServiceName $service.Config.Name -HealthEndpoint $service.Config.HealthEndpoint)) {
                        $allHealthy = $false
                    }
                } else {
                    $allHealthy = $false
                }
            }
            
            if ($allHealthy) {
                Write-Host "All services are healthy" -ForegroundColor Green
            }
            
            Start-Sleep -Seconds $HealthCheckInterval
        }
    } -ArgumentList $runningServices, $HealthCheckInterval, $Services
    
    # Wait for user interruption
    Write-Log "Services are running. Press Ctrl+C to stop all services." -Level Info
    
    try {
        while ($true) {
            Start-Sleep -Seconds 1
            
            # Check if any services have died
            foreach ($service in $runningServices) {
                if ($service.Process -and $service.Process.HasExited) {
                    Write-Log "$($service.Config.Name) has stopped unexpectedly" -Level Warning
                    
                    # Attempt to restart
                    $newProcess = Start-Service -ServiceConfig $service.Config
                    if ($newProcess) {
                        $service.Process = $newProcess
                        Write-Log "$($service.Config.Name) restarted successfully" -Level Success
                    } else {
                        Write-Log "$($service.Config.Name) failed to restart" -Level Error
                    }
                }
            }
        }
    } catch {
        # User interrupted with Ctrl+C
        Write-Log "Shutting down services..." -Level Info
    }
    
} catch {
    Write-Log "Critical error: $($_.Exception.Message)" -Level Error
    exit 1
} finally {
    # Cleanup
    Write-Log "Stopping all services..." -Level Info
    
    # Stop monitoring job
    if ($monitoringJob) {
        Stop-Job $monitoringJob
        Remove-Job $monitoringJob
    }
    
    # Stop all running processes
    foreach ($service in $runningServices) {
        if ($service.Process -and -not $service.Process.HasExited) {
            try {
                Stop-Process -Id $service.Process.Id -Force
                Write-Log "Stopped $($service.Config.Name)" -Level Info
            } catch {
                Write-Log "Failed to stop $($service.Config.Name): $($_.Exception.Message)" -Level Error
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