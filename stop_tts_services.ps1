#!/usr/bin/env pwsh
<#
.SYNOPSIS
    TTS Application Service Stopper
    
.DESCRIPTION
    Gracefully stops all TTS application services and cleans up processes.
    
.PARAMETER Force
    Force stop all Python processes (use with caution)
    
.EXAMPLE
    .\stop_tts_services.ps1
    
.EXAMPLE
    .\stop_tts_services.ps1 -Force
#>

param(
    [switch]$Force
)

#region Configuration
$ScriptName = "TTS Service Stopper"
$Version = "1.0.0"
$ProjectRoot = $PSScriptRoot
$PidFile = "$ProjectRoot\tts_services.pid"
$LogFile = "$ProjectRoot\logs\tts_service_stopper.log"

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
                    Start-Sleep -Seconds 1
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

function Stop-TTSServices {
    Write-Log "Stopping TTS services..." -Level Info
    
    # Stop services on known ports
    $ports = @(8000, 8001, 8002, 8003, 8004, 8005)
    
    foreach ($port in $ports) {
        Write-Log "Checking port $port..." -Level Info
        Stop-ProcessByPort -Port $port
    }
    
    # Stop processes from PID file if it exists
    if (Test-Path $PidFile) {
        Write-Log "Stopping processes from PID file..." -Level Info
        try {
            $pids = Get-Content $PidFile -ErrorAction Stop
            $pidList = $pids -split ','
            
                        foreach ($processId in $pidList) {
                if ($processId -and $processId -ne "0") {
                    Write-Log "Stopping process PID $processId" -Level Warning
                    try {
                        Stop-Process -Id $processId -Force -ErrorAction Stop
                        Write-Log "Successfully stopped process PID $processId" -Level Success
                    } catch {
                        $errorMsg = $_.Exception.Message
                        Write-Log ("Failed to stop process PID " + $processId + ": " + $errorMsg) -Level Error
                    }
                }
            }
                        } catch {
                    $errorMsg = $_.Exception.Message
                    Write-Log ("Error reading PID file: " + $errorMsg) -Level Error
                }
        
        # Remove PID file
        try {
            Remove-Item $PidFile -Force -ErrorAction Stop
            Write-Log "Removed PID file" -Level Success
                        } catch {
                    $errorMsg = $_.Exception.Message
                    Write-Log ("Failed to remove PID file: " + $errorMsg) -Level Error
                }
    }
    
    # Force stop all Python processes if requested
    if ($Force) {
        Write-Log "Force stopping all Python processes..." -Level Warning
        try {
            $pythonProcesses = Get-Process -Name "python" -ErrorAction SilentlyContinue
            foreach ($process in $pythonProcesses) {
                Write-Log "Force stopping Python process PID $($process.Id)" -Level Warning
                try {
                    Stop-Process -Id $process.Id -Force -ErrorAction Stop
                    Write-Log "Successfully stopped Python process PID $($process.Id)" -Level Success
                                        } catch {
                            $errorMsg = $_.Exception.Message
                            Write-Log ("Failed to stop Python process PID " + $process.Id + ": " + $errorMsg) -Level Error
                        }
            }
        } catch {
            Write-Log "No Python processes found to stop" -Level Info
        }
    }
    
    # Clean up any remaining processes that might be TTS-related
    Write-Log "Cleaning up any remaining TTS-related processes..." -Level Info
    try {
        $allProcesses = Get-Process -ErrorAction SilentlyContinue | Where-Object {
            $_.ProcessName -eq "python" -or 
            $_.ProcessName -eq "uvicorn" -or
            $_.ProcessName -eq "manage"
        }
        
        foreach ($process in $allProcesses) {
            Write-Log "Stopping $($process.ProcessName) process PID $($process.Id)" -Level Warning
            try {
                Stop-Process -Id $process.Id -Force -ErrorAction Stop
                Write-Log "Successfully stopped $($process.ProcessName) process PID $($process.Id)" -Level Success
                                    } catch {
                            $errorMsg = $_.Exception.Message
                            Write-Log ("Failed to stop " + $process.ProcessName + " process PID " + $process.Id + ": " + $errorMsg) -Level Error
                        }
        }
    } catch {
        Write-Log "No additional processes found to stop" -Level Info
    }
}

function Show-RunningServices {
    Write-Log "Checking for running TTS services..." -Level Info
    
    $ports = @(8000, 8001, 8002, 8003, 8004, 8005)
    $runningServices = @()
    
    foreach ($port in $ports) {
        try {
            $connection = New-Object System.Net.Sockets.TcpClient
            $connection.Connect("localhost", $port)
            $connection.Close()
            $runningServices += "Port $port"
        } catch {
            # Port is not in use
        }
    }
    
    if ($runningServices.Count -gt 0) {
        Write-Log "Found running services on: $($runningServices -join ', ')" -Level Warning
    } else {
        Write-Log "No running TTS services found" -Level Success
    }
}
#endregion

#region Main Execution
try {
    # Display banner
    Write-Host "`n" -NoNewline
    Write-Host "🛑 $ScriptName v$Version" -ForegroundColor Red
    Write-Host "=" * 60 -ForegroundColor Red
    
    if ($Force) {
        Write-Host "Force mode enabled - will stop ALL Python processes!" -ForegroundColor Yellow
    }
    
    Write-Host "=" * 60 -ForegroundColor Red
    
    # Show currently running services
    Show-RunningServices
    
    # Stop services
    Stop-TTSServices
    
    # Final check
    Start-Sleep -Seconds 2
    Show-RunningServices
    
    Write-Log "TTS services stopped successfully!" -Level Success
    
} catch {
    $errorMsg = $_.Exception.Message
    Write-Log ("Critical error: " + $errorMsg) -Level Error
    exit 1
}
#endregion 