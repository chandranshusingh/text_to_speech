#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Simple TTS Application Startup Script - Focused and Efficient
    
.DESCRIPTION
    Streamlined startup script that focuses on the core task:
    1. Check if server is already running (and healthy)
    2. Kill existing Python processes if needed
    3. Start TTS server from correct directory
    4. Verify server is responding
    
.PARAMETER Port
    Port number for the FastAPI server (default: 8000)
    
.PARAMETER ForceRestart
    Force restart by killing existing processes
    
.PARAMETER DevMode
    Enable development mode with hot-reload
#>

param(
    [int]$Port = 8000,
    [switch]$ForceRestart,
    [switch]$DevMode
)

# Configuration - Script is in tools/, so project root is one level up
$ProjectRoot = Split-Path $PSScriptRoot -Parent
$LogFile = "$PSScriptRoot\logs\startup_simple_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"

# Ensure logs directory exists (in tools directory where script is located)
if (-not (Test-Path "$PSScriptRoot\logs")) {
    New-Item -ItemType Directory -Path "$PSScriptRoot\logs" -Force | Out-Null
}

function Write-Log {
    param([string]$Message, [string]$Level = "INFO", [string]$Color = "Cyan")
    
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"
    
    # Console output with color
    $consoleColor = switch ($Level) {
        "ERROR" { "Red" }
        "WARNING" { "Yellow" }
        "SUCCESS" { "Green" }
        "INFO" { $Color }
        default { "White" }
    }
    Write-Host $logMessage -ForegroundColor $consoleColor
    
    # Log to file
    Add-Content -Path $LogFile -Value $logMessage -ErrorAction SilentlyContinue
}

Write-Log "TTS APPLICATION STARTUP (SIMPLE & FOCUSED)" "INFO" "Magenta"
Write-Log "=" * 60 "INFO" "Gray"
Write-Log "Script Location: $PSScriptRoot" "INFO"
Write-Log "Project Root: $ProjectRoot" "INFO"

# STEP 1: Check if server is already running and healthy
Write-Log "STEP 1: Checking for existing TTS server..." "INFO"
try {
    $response = Invoke-WebRequest -Uri "http://localhost:$Port/health" -TimeoutSec 5 -ErrorAction Stop
    if ($response.StatusCode -eq 200) {
        Write-Log "SUCCESS: TTS server is already running and healthy on port $Port" "SUCCESS"
        
        if (-not $ForceRestart) {
            Write-Log "URL: Server URL: http://localhost:$Port" "INFO"
            Write-Log "API DOCS: API Docs: http://localhost:$Port/docs" "INFO"
            Write-Log "HEALTH: Health Check: http://localhost:$Port/health" "INFO"
            Write-Log "INFO: Use -ForceRestart to restart the server" "INFO" "Yellow"
            exit 0
        } else {
            Write-Log "INFO: Force restart requested, will kill existing server..." "WARNING"
        }
    }
} catch {
    Write-Log "INFO: No healthy server found on port $Port, will start new instance" "INFO"
}

# STEP 2: Kill existing Python processes (only if needed)
if ($ForceRestart -or (Get-Process -Name "python*" -ErrorAction SilentlyContinue)) {
    Write-Log "STEP 2: Cleaning up existing Python processes..." "INFO"
    try {
        $pythonProcesses = Get-Process -Name "python*" -ErrorAction SilentlyContinue
        if ($pythonProcesses) {
            Write-Log "Found $($pythonProcesses.Count) Python processes to terminate" "INFO"
            foreach ($process in $pythonProcesses) {
                Write-Log "Killing PID $($process.Id)" "INFO"
                taskkill /PID $process.Id /F /T 2>$null
            }
            Start-Sleep -Seconds 3
            Write-Log "SUCCESS: Python processes cleaned up" "SUCCESS"
        } else {
            Write-Log "SUCCESS: No existing Python processes found" "SUCCESS"
        }
    } catch {
        Write-Log "WARNING: Process cleanup had issues: $($_.Exception.Message)" "WARNING"
    }
} else {
    Write-Log "STEP 2: No process cleanup needed" "INFO"
}

# STEP 3: Verify voice samples are present
Write-Log "STEP 3: Verifying voice sample environment..." "INFO"
$voiceSamplesDir = "$ProjectRoot\media\voice_samples"
$requiredSamples = @(
    "female_engligh_sample.wav",
    "male_engligh_sample.wav",
    "female_hindi_sample_storyteller.wav",
    "male_hindi_sample_storyteller.wav",
    "male_hindi_sample_narration.wav"
)

$missingCount = 0
foreach ($sample in $requiredSamples) {
    $samplePath = "$voiceSamplesDir\$sample"
    if (Test-Path $samplePath) {
        $fileSize = (Get-Item $samplePath).Length / 1KB
        Write-Log "  [OK] $sample ($([math]::Round($fileSize, 2)) KB)" "INFO" "Green"
    } else {
        Write-Log "  [MISSING] $sample" "WARNING"
        $missingCount++
    }
}

if ($missingCount -gt 0) {
    Write-Log "WARNING: $missingCount voice sample(s) missing. Application may not work correctly." "WARNING"
} else {
    Write-Log "SUCCESS: All voice samples verified (5/5 present)" "SUCCESS"
}

# STEP 4: Ensure virtual environment is activated
Write-Log "STEP 4: Checking virtual environment..." "INFO"
if (-not $env:VIRTUAL_ENV) {
    Write-Log "Virtual environment not active, checking if it exists..." "INFO"
    $venvActivate = "$ProjectRoot\venv\Scripts\Activate.ps1"
    
    if (Test-Path $venvActivate) {
        # Virtual environment exists, try to activate it
        Write-Log "Found existing virtual environment, activating..." "INFO"
        try {
            & $venvActivate
            Write-Log "SUCCESS: Virtual environment activated" "SUCCESS"
        } catch {
            Write-Log "ERROR: Failed to activate virtual environment: $($_.Exception.Message)" "ERROR"
            exit 1
        }
    } else {
        # Virtual environment doesn't exist, create it using activate_venv.ps1
        Write-Log "Virtual environment not found, creating new one..." "INFO"
        $activateVenvScript = "$PSScriptRoot\activate_venv.ps1"
        
        if (Test-Path $activateVenvScript) {
            Write-Log "Running activate_venv.ps1 to create virtual environment..." "INFO"
            try {
                # Run activate_venv.ps1 to create and activate the virtual environment
                & $activateVenvScript
                Write-Log "SUCCESS: Virtual environment created and activated" "SUCCESS"
            } catch {
                Write-Log "ERROR: Failed to create virtual environment: $($_.Exception.Message)" "ERROR"
                exit 1
            }
        } else {
            Write-Log "ERROR: activate_venv.ps1 script not found at: $activateVenvScript" "ERROR"
            exit 1
        }
    }
} else {
    Write-Log "SUCCESS: Virtual environment already active: $env:VIRTUAL_ENV" "SUCCESS"
}

# STEP 5: Check port availability
Write-Log "STEP 5: Checking port $Port availability..." "INFO"
try {
    $tcpClient = New-Object System.Net.Sockets.TcpClient
    $tcpClient.Connect("localhost", $Port)
    $tcpClient.Close()
    Write-Log "WARNING: Port $Port is in use, attempting to free it..." "WARNING"
    
    # Try to find and kill process using the port
    $netstatOutput = netstat -ano | Select-String ":$Port "
    if ($netstatOutput) {
        $processId = ($netstatOutput -split "\s+")[-1]
        Write-Log "Killing process $processId using port $Port" "INFO"
        taskkill /PID $processId /F 2>$null
        Start-Sleep -Seconds 2
    }
} catch {
    Write-Log "SUCCESS: Port $Port is available" "SUCCESS"
}

# STEP 6: Start TTS server from correct directory
Write-Log "STEP 6: Starting TTS server..." "INFO"
try {
    # Verify directory structure
    $webInterfaceDir = "$ProjectRoot\web_interface"
    $fastApiAppDir = "$webInterfaceDir\fastapi_app"
    
    Write-Log "PATH: Checking web interface dir: $webInterfaceDir" "INFO"
    if (-not (Test-Path $webInterfaceDir)) {
        Write-Log "ERROR: Web interface directory not found: $webInterfaceDir" "ERROR"
        exit 1
    }
    
    Write-Log "PATH: Checking FastAPI app dir: $fastApiAppDir" "INFO"
    if (-not (Test-Path $fastApiAppDir)) {
        Write-Log "ERROR: FastAPI app directory not found: $fastApiAppDir" "ERROR"
        exit 1
    }
    
    Write-Log "PATH: Checking main.py: $fastApiAppDir\main.py" "INFO"
    if (-not (Test-Path "$fastApiAppDir\main.py")) {
        Write-Log "ERROR: FastAPI main.py not found: $fastApiAppDir\main.py" "ERROR"
        exit 1
    }
    
    Write-Log "SUCCESS: Directory structure verified" "SUCCESS"
    
    # Change to web_interface directory
    $originalLocation = Get-Location
    Set-Location $webInterfaceDir
    
    # Set environment variables
    $env:PYTHONUNBUFFERED = "1"
    $env:PYTHONPATH = "$ProjectRoot;$ProjectRoot\src"
    
    # Prepare uvicorn command
    $uvicornArgs = @(
        "-m", "uvicorn",
        "fastapi_app.main:app",
        "--host", "0.0.0.0",
        "--port", $Port.ToString(),
        "--log-level", "info"
    )
    
    if ($DevMode) {
        $uvicornArgs += @("--reload")
        Write-Log "INFO: Development mode enabled" "INFO"
    }
    
    $commandLine = "python " + ($uvicornArgs -join " ")
    Write-Log "Starting server: $commandLine" "INFO"
    Write-Log "Working directory: $webInterfaceDir" "INFO"
    
    # Start the server
    Start-Process -FilePath "python" -ArgumentList $uvicornArgs -WorkingDirectory $webInterfaceDir -NoNewWindow
    
    # Restore location
    Set-Location $originalLocation
    
    Write-Log "SUCCESS: Server started successfully!" "SUCCESS"
    Write-Log "URL: Server URL: http://localhost:$Port" "INFO"
    Write-Log "API DOCS: API Docs: http://localhost:$Port/docs" "INFO"
    Write-Log "HEALTH: Health Check: http://localhost:$Port/health" "INFO"
    
} catch {
    Write-Log "ERROR: Server startup failed: $($_.Exception.Message)" "ERROR"
    if ($originalLocation) {
        Set-Location $originalLocation
    }
    exit 1
}

# STEP 7: Wait for server to be ready
Write-Log "STEP 7: Waiting for server to be ready..." "INFO"
$maxAttempts = 15
$attempt = 0

while ($attempt -lt $maxAttempts) {
    $attempt++
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:$Port/health" -TimeoutSec 3 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            Write-Log "SUCCESS: Server is ready and responding!" "SUCCESS"
            Write-Log "SUCCESS: TTS Application started successfully!" "SUCCESS"
            Write-Log "" "INFO"
            Write-Log "VOICE SYSTEM: New voice samples active (5 samples)" "INFO" "Cyan"
            Write-Log "  - Hindi: Male Narration, Male Storyteller, Female Storyteller" "INFO" "Cyan"
            Write-Log "  - English: Male Voice, Female Voice" "INFO" "Cyan"
            Write-Log "=" * 60 "INFO" "Gray"
            break
        }
    } catch {
        Write-Log "WAITING: Attempt $attempt/$maxAttempts - Server not ready yet..." "INFO"
        Start-Sleep -Seconds 2
    }
}

if ($attempt -eq $maxAttempts) {
    Write-Log "WARNING: Server may still be initializing. Check http://localhost:$Port/health manually." "WARNING"
} else {
    Write-Log "READY: Ready to use! Open http://localhost:$Port in your browser." "SUCCESS"
}

Write-Log "INFO: Startup completed. Check logs at: $LogFile" "INFO"
