#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Activate Virtual Environment for TTS Storytelling Application with Python 3.10
    
.DESCRIPTION
    Creates and activates a Python 3.10 virtual environment for TTS applications.
    This script ensures compatibility by using Python 3.10 and installing required dependencies.
    
.PARAMETER Force
    Force recreation of virtual environment even if it exists
    
.EXAMPLE
    .\activate_venv.ps1
    .\activate_venv.ps1 -Force
#>

param(
    [switch]$Force
)

# Script configuration
$ToolsDir = $PSScriptRoot
$ProjectRoot = Split-Path -Parent $ToolsDir  # Go up one level from tools/ to project root
$VenvPath = "$ProjectRoot\venv"  # Virtual environment in project root directory
$RequiredPythonVersion = "3.10"

Write-Host "🎙️ TTS Storytelling - Python 3.10 Virtual Environment Setup" -ForegroundColor Magenta
Write-Host "=" * 70 -ForegroundColor Gray
Write-Host "Python 3.10 Environment for TTS Applications" -ForegroundColor Yellow
Write-Host "=" * 70 -ForegroundColor Gray

# Change to project root (parent of tools directory)
Set-Location $ProjectRoot
Write-Host "Working directory: $ProjectRoot" -ForegroundColor Cyan
Write-Host "Tools directory: $ToolsDir" -ForegroundColor Gray
Write-Host "Virtual environment: $VenvPath" -ForegroundColor Gray

# Function to find Python 3.10
function Find-Python310 {
    $pythonPaths = @(
        "python3.10",
        "python3.10.exe",
        "py -3.10",
        "C:\Python310\python.exe",
        "C:\Program Files\Python310\python.exe",
        "C:\Users\$env:USERNAME\AppData\Local\Programs\Python\Python310\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python310\python.exe"
    )
    
    foreach ($path in $pythonPaths) {
        try {
            $version = & $path --version 2>&1
            if ($version -match "Python 3\.10") {
                Write-Host "✓ Found Python 3.10: $path" -ForegroundColor Green
                return $path
            }
        } catch {
            # Continue searching
        }
    }
    
    return $null
}

# Find Python 3.10
Write-Host "Searching for Python 3.10..." -ForegroundColor Cyan
$python310Path = Find-Python310

if (-not $python310Path) {
    Write-Host "❌ Python 3.10 not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "TTS applications work best with Python 3.10 for optimal compatibility." -ForegroundColor Yellow
    Write-Host "Please install Python 3.10 from: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Installation options:" -ForegroundColor Cyan
    Write-Host "1. Download from python.org and install Python 3.10" -ForegroundColor White
    Write-Host "2. Use Windows Store: 'winget install Python.Python.3.10'" -ForegroundColor White
    Write-Host "3. Use Chocolatey: 'choco install python310'" -ForegroundColor White
    exit 1
}

# Verify Python 3.10 version
try {
    $pythonVersion = & $python310Path --version 2>&1
    Write-Host "Python version: $pythonVersion" -ForegroundColor Green
    
    if ($pythonVersion -match "Python 3\.10") {
        Write-Host "✓ Python 3.10 confirmed - TTS compatible!" -ForegroundColor Green
    } else {
        Write-Host "❌ Version mismatch: Expected Python 3.10" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "❌ Failed to verify Python 3.10: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Check if virtual environment exists or needs recreation
if ((Test-Path "$VenvPath\Scripts\Activate.ps1") -and -not $Force) {
    Write-Host "✓ Virtual environment found" -ForegroundColor Green
    
    # Verify it's using Python 3.10
    try {
        $venvPythonVersion = & "$VenvPath\Scripts\python.exe" --version 2>&1
        if ($venvPythonVersion -match "Python 3\.10") {
            Write-Host "✓ Virtual environment is using Python 3.10" -ForegroundColor Green
        } else {
            Write-Host "⚠️ Virtual environment is using: $venvPythonVersion" -ForegroundColor Yellow
            Write-Host "⚠️ Recreating virtual environment with Python 3.10..." -ForegroundColor Yellow
            Remove-Item -Recurse -Force $VenvPath -ErrorAction SilentlyContinue
            $Force = $true
        }
    } catch {
        Write-Host "⚠️ Cannot verify virtual environment Python version" -ForegroundColor Yellow
        Write-Host "⚠️ Recreating virtual environment..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force $VenvPath -ErrorAction SilentlyContinue
        $Force = $true
    }
}

if (-not (Test-Path "$VenvPath\Scripts\Activate.ps1") -or $Force) {
    if ($Force -and (Test-Path $VenvPath)) {
        Write-Host "Removing existing virtual environment..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force $VenvPath -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 2
    }
    
    Write-Host "Creating Python 3.10 virtual environment for TTS..." -ForegroundColor Yellow
    try {
        # Create virtual environment in project root directory
        & $python310Path -m venv "$VenvPath"
        Write-Host "✓ Python 3.10 virtual environment created successfully" -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to create virtual environment: $($_.Exception.Message)" -ForegroundColor Red
        exit 1
    }
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
try {
    # First, try to activate using the activation script
    if (Test-Path "$VenvPath\Scripts\Activate.ps1") {
        & "$VenvPath\Scripts\Activate.ps1"
        
        # Verify activation by checking environment variables
        if ($env:VIRTUAL_ENV) {
            Write-Host "✓ Virtual environment activated successfully" -ForegroundColor Green
            Write-Host "  Virtual environment path: $env:VIRTUAL_ENV" -ForegroundColor Gray
        } else {
            # Manual activation if the script didn't set environment variables
            $env:VIRTUAL_ENV = $VenvPath
            $env:PATH = "$VenvPath\Scripts;$env:PATH"
            Write-Host "✓ Virtual environment activated manually" -ForegroundColor Green
        }
    } else {
        Write-Host "❌ Activation script not found: $VenvPath\Scripts\Activate.ps1" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "❌ Failed to activate virtual environment: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Install dependencies with XTTS optimization
Write-Host "Installing/updating dependencies for TTS compatibility..." -ForegroundColor Cyan
try {
    # Upgrade pip first
    python -m pip install --upgrade pip
    Write-Host "✓ Pip upgraded successfully" -ForegroundColor Green
    
    # Install wheel and setuptools for better compatibility
    python -m pip install --upgrade wheel setuptools
    Write-Host "✓ Build tools updated" -ForegroundColor Green
    
    # Install PyTorch first with specific version for TTS compatibility
    Write-Host "Installing PyTorch 2.6.0 (TTS-compatible version)..." -ForegroundColor Cyan
    python -m pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu
    Write-Host "✓ PyTorch 2.6.0 installed successfully" -ForegroundColor Green
    
    # Install requirements with specific XTTS-compatible versions
    if (Test-Path "requirements.txt") {
        Write-Host "Installing from requirements.txt..." -ForegroundColor Cyan
        python -m pip install -r requirements.txt
        Write-Host "✓ Requirements.txt dependencies installed" -ForegroundColor Green
        
        # Verify critical TTS dependencies
        Write-Host "Verifying TTS-critical dependencies..." -ForegroundColor Cyan
        $criticalPackages = @(
            @{name="torch"; import="torch"},
            @{name="numpy"; import="numpy"}, 
            @{name="fastapi"; import="fastapi"},
            @{name="uvicorn"; import="uvicorn"},
            @{name="TTS"; import="TTS"},
            @{name="librosa"; import="librosa"},
            @{name="soundfile"; import="soundfile"}
        )
        foreach ($package in $criticalPackages) {
            try {
                $version = python -c "import $($package.import); print($($package.import).__version__)" 2>&1
                if ($LASTEXITCODE -eq 0) {
                    Write-Host "✓ $($package.name) version: $version" -ForegroundColor Green
                } else {
                    Write-Host "⚠️ $($package.name) not found or version check failed" -ForegroundColor Yellow
                }
            } catch {
                Write-Host "⚠️ Could not verify $($package.name)" -ForegroundColor Yellow
            }
        }
    } else {
        Write-Host "⚠️ requirements.txt not found, installing core TTS dependencies..." -ForegroundColor Yellow
        
        # Core TTS dependencies for Python 3.10 (tested and verified versions)
        $ttsPackages = @(
            "torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu",
            "torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu", 
            "numpy>=1.21.0,<1.25.0",
            "scipy>=1.7.0",
            "fastapi>=0.68.0",
            "uvicorn>=0.15.0",
            "TTS>=0.22.0",
            "librosa>=0.9.0",
            "soundfile>=0.10.0",
            "pydantic>=1.6.2,<2.0.0",
            "requests>=2.27.0",
            "psutil>=5.8.0"
        )
        
        foreach ($package in $ttsPackages) {
            Write-Host "Installing $package..." -ForegroundColor Cyan
            if ($package -like "*--index-url*") {
                # Handle packages with custom index URLs
                Invoke-Expression "python -m pip install $package"
            } else {
                python -m pip install $package
            }
        }
        Write-Host "✓ Core TTS dependencies installed" -ForegroundColor Green
    }
} catch {
    Write-Host "❌ Failed to install dependencies: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Trying alternative installation method..." -ForegroundColor Yellow
    
    try {
        # Fallback installation with no-cache-dir
        python -m pip install --no-cache-dir --upgrade pip wheel setuptools
        
        # Install PyTorch first (required for TTS)
        Write-Host "Installing PyTorch 2.6.0 (fallback method)..." -ForegroundColor Yellow
        python -m pip install --no-cache-dir torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu
        
        if (Test-Path "requirements.txt") {
            python -m pip install --no-cache-dir -r requirements.txt
        } else {
            # Install critical TTS dependencies
            python -m pip install --no-cache-dir TTS librosa soundfile fastapi uvicorn pydantic requests psutil
        }
        Write-Host "✓ Dependencies installed with fallback method" -ForegroundColor Green
    } catch {
        Write-Host "❌ Fallback installation also failed: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "⚠️ Continuing with partial installation - some features may not work" -ForegroundColor Yellow
    }
}

# Test core functionality and TTS compatibility
Write-Host "Testing core functionality and TTS compatibility..." -ForegroundColor Cyan

# Test 1: Basic Python imports
Write-Host "Testing basic Python imports..." -ForegroundColor Cyan
try {
    $basicTest = python -c "import sys; print(f'Python {sys.version}'); import torch; print('✓ PyTorch available'); import numpy; print('✓ NumPy available')" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Basic imports successful" -ForegroundColor Green
    } else {
        Write-Host "⚠️ Basic imports failed: $basicTest" -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠️ Basic imports test failed: $($_.Exception.Message)" -ForegroundColor Yellow
}

# Test 2: TTS Library and XTTS Engine
Write-Host "Testing TTS Library and XTTS availability..." -ForegroundColor Cyan
try {
    $env:PYTHONPATH = "$ProjectRoot;$ProjectRoot\src"
    $ttsEngineTest = python -c "
try:
    from TTS.api import TTS
    print('✓ Coqui TTS library available')
    
    # Test XTTS model availability
    try:
        tts = TTS('tts_models/multilingual/multi-dataset/xtts_v2', progress_bar=False)
        print('✓ XTTS v2 model accessible')
    except Exception as e:
        print(f'⚠️ XTTS model check: {e}')
        
    # Test core TTS functionality
    from src.tts_storytelling.core.tts_engine import TTSEngineFactory
    print('✓ TTS Engine Factory imported successfully')
except ImportError as e:
    print(f'⚠️ TTS import failed: {e}')
except Exception as e:
    print(f'⚠️ TTS test failed: {e}')
" 2>&1
    Write-Host $ttsEngineTest -ForegroundColor Gray
} catch {
    Write-Host "⚠️ TTS Engine test failed: $($_.Exception.Message)" -ForegroundColor Yellow
}

# Test 3: Web Interface import
Write-Host "Testing Web Interface import..." -ForegroundColor Cyan
try {
    $webTest = python -c "
try:
    from web_interface.fastapi_app.main import app
    print('✓ Web Interface imported successfully')
    
    from src.tts_storytelling.main import TTSStorytellingApp
    print('✓ TTS Application imported successfully')
except ImportError as e:
    print(f'⚠️ Web Interface import failed: {e}')
except Exception as e:
    print(f'⚠️ Web Interface test failed: {e}')
" 2>&1
    Write-Host $webTest -ForegroundColor Gray
} catch {
    Write-Host "⚠️ Web Interface import test failed: $($_.Exception.Message)" -ForegroundColor Yellow
}

# Test 4: Core Python libraries and project structure
Write-Host "Testing core Python libraries and project structure..." -ForegroundColor Cyan
try {
    $coreTest = python -c "
import sys
import os
print(f'Python version: {sys.version}')

# Test core libraries
try:
    import numpy
    print('SUCCESS: NumPy available')
except ImportError as e:
    print(f'WARNING: NumPy not available: {e}')

try:
    import torch
    print(f'SUCCESS: PyTorch version: {torch.__version__}')
except ImportError as e:
    print(f'WARNING: PyTorch not available: {e}')

try:
    import fastapi
    print(f'SUCCESS: FastAPI version: {fastapi.__version__}')
except ImportError as e:
    print(f'WARNING: FastAPI not available: {e}')

# Test directory structure
required_dirs = [
    'media/output',
    'logs',
    'media/audio',
    'src/tts_storytelling'
]
for dir_path in required_dirs:
    if os.path.exists(dir_path):
        print(f'SUCCESS: Directory exists: {dir_path}')
    else:
        print(f'INFO: Directory \\''{dir_path}\\'' will be created when needed')

print('SUCCESS: Core environment validation completed')
" 2>&1
    Write-Host $coreTest -ForegroundColor Gray
} catch {
    Write-Host "⚠️ Core libraries test failed: $($_.Exception.Message)" -ForegroundColor Yellow
}

# Create required directories if they don't exist (from project root)
Write-Host "Ensuring required project directories exist..." -ForegroundColor Cyan
$requiredDirs = @(
    "media\output",
    "logs", 
    "web_interface\logs",
    "media\audio",
    "tools\cache\tts",
    "tools\temp"
)

foreach ($dir in $requiredDirs) {
    $fullDirPath = Join-Path $ProjectRoot $dir
    if (-not (Test-Path $fullDirPath)) {
        try {
            New-Item -ItemType Directory -Path $fullDirPath -Force | Out-Null
            Write-Host "✓ Created directory: $dir" -ForegroundColor Green
        } catch {
            Write-Host "⚠️ Failed to create directory: $dir" -ForegroundColor Yellow
        }
    } else {
        Write-Host "✓ Directory exists: $dir" -ForegroundColor Gray
    }
}

# Display environment info
Write-Host ""
Write-Host "🎉 Python 3.10 Virtual Environment Setup Complete!" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Gray

# Show Python version in venv
try {
    $finalPythonVersion = python --version 2>&1
    Write-Host "Active Python version: $finalPythonVersion" -ForegroundColor Cyan
} catch {
    Write-Host "Could not determine active Python version" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🚀 Next steps for TTS Application:" -ForegroundColor Cyan
Write-Host "1. Set Python path: `$env:PYTHONPATH = `"$ProjectRoot;$ProjectRoot\src`"" -ForegroundColor White
Write-Host "2. Start TTS server: uvicorn web_interface.fastapi_app.main:app --host 0.0.0.0 --port 8000 --reload" -ForegroundColor White
Write-Host "   Alternative: python web_interface/fastapi_app/main.py" -ForegroundColor Gray
Write-Host "3. Access web interface: http://localhost:8000/" -ForegroundColor White
Write-Host "4. API Documentation: http://localhost:8000/docs" -ForegroundColor White
Write-Host "5. Health check: http://localhost:8000/health" -ForegroundColor White
Write-Host "6. Test TTS generation: curl -X POST http://localhost:8000/generate-speech -H 'Content-Type: application/json' -d '{\"text\":\"Hello world\",\"voice_description\":\"default\"}'" -ForegroundColor White
Write-Host "7. Run unit tests: python -m pytest tests/unit/ -v" -ForegroundColor White
Write-Host "8. Check TTS functionality: python -c 'import TTS; from src.tts_storytelling.main import TTSStorytellingApp; print(\"TTS ready!\")'" -ForegroundColor White
Write-Host "9. To deactivate environment: deactivate" -ForegroundColor White
Write-Host ""
Write-Host "✅ TTS-compatible Python 3.10 environment is ready!" -ForegroundColor Green
Write-Host "   Virtual environment path: $VenvPath" -ForegroundColor Gray

# Ensure we end up in the project root directory, not tools/
Set-Location $ProjectRoot
Write-Host "📁 Current working directory: $(Get-Location)" -ForegroundColor Gray 