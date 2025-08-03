#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Update pip in virtual environment and system-wide
    
.DESCRIPTION
    Updates pip to the latest version in both the virtual environment
    and system-wide Python installations to eliminate upgrade notices.
    
.EXAMPLE
    .\update_pip.ps1
#>

param()

$ScriptName = "Pip Updater"
$Version = "1.0.0"

# Color scheme
$Colors = @{
    Info = 'Cyan'
    Success = 'Green'
    Warning = 'Yellow'
    Error = 'Red'
}

function Write-Log {
    param([string]$Message, [string]$Level = 'Info')
    
    $color = $Colors[$Level]
    Write-Host $Message -ForegroundColor $color
}

try {
    Write-Host "`n🔄 $ScriptName v$Version" -ForegroundColor Magenta
    Write-Host "=" * 50 -ForegroundColor Magenta
    
    # Update pip in virtual environment if activated
    if (Test-Path "venv\Scripts\Activate.ps1") {
        Write-Log "Activating virtual environment..." -Level Info
        & "venv\Scripts\Activate.ps1"
        
        Write-Log "Updating pip in virtual environment..." -Level Info
        try {
            python -m pip install --upgrade pip --quiet
            $venvPipVersion = python -m pip --version
            Write-Log "Virtual environment pip updated: $venvPipVersion" -Level Success
        } catch {
            $errorMsg = $_.Exception.Message
            Write-Log "Failed to update virtual environment pip: $errorMsg" -Level Error
        }
    } else {
        Write-Log "Virtual environment not found" -Level Warning
    }
    
    # Update system pip for Python 3.10
    Write-Log "Updating system pip for Python 3.10..." -Level Info
    try {
        python3.10 -m pip install --upgrade pip --quiet --user
        $systemPipVersion = python3.10 -m pip --version
        Write-Log "Python 3.10 pip updated: $systemPipVersion" -Level Success
    } catch {
        $errorMsg = $_.Exception.Message
        Write-Log "Failed to update Python 3.10 pip: $errorMsg" -Level Error
    }
    
    # Update system pip for Python 3.13 (if available)
    Write-Log "Updating system pip for Python 3.13..." -Level Info
    try {
        python3.13 -m pip install --upgrade pip --quiet --user
        $systemPip313Version = python3.13 -m pip --version
        Write-Log "Python 3.13 pip updated: $systemPip313Version" -Level Success
    } catch {
        Write-Log "Python 3.13 not available or update failed" -Level Info
    }
    
    Write-Host "`n" -NoNewline
    Write-Log "Pip update completed!" -Level Success
    Write-Host "=" * 50 -ForegroundColor Magenta
    
} catch {
    $errorMsg = $_.Exception.Message
    Write-Log "Critical error: $errorMsg" -Level Error
    exit 1
}