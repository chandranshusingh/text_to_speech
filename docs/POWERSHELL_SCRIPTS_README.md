# 💻 PowerShell Scripts - TTS Storytelling Application

**Last Updated:** 2025-02-08  
**Scripts Version:** 2.0.0

---

## 📋 **Table of Contents**

### **🎯 Quick Navigation**
- [Scripts Overview](#scripts-overview)
- [Quick Start](#quick-start)
- [Features](#features)
- [Web Interfaces](#web-interfaces)
- [Monitoring](#monitoring)
- [Troubleshooting](#troubleshooting)
- [Security Notes](#security-notes)
- [Requirements](#requirements)
- [Usage Examples](#usage-examples)
- [Support](#support)
- [Quick Commands](#quick-commands)
- [Success Indicators](#success-indicators)
- [Workflow](#workflow)
- [Current Status](#current-status)

### **📁 Detailed Sections**
- [start_tts_services.ps1](#start_tts_servicesps1)
- [stop_tts_services.ps1](#stop_tts_servicesps1)
- [Start Services (Default)](#start-services-default)
- [Start Specific Interface](#start-specific-interface)
- [Stop Services](#stop-services)
- [Service Management](#service-management)
- [Error Handling](#error-handling)
- [Default URLs (Port 3003)](#default-urls-port-3003)
- [API Endpoints](#api-endpoints)
- [Real-time Status](#real-time-status)
- [Log Files](#log-files)
- [Common Issues](#common-issues)
- [Manual Cleanup](#manual-cleanup)
- [Network Access](#network-access)
- [Process Management](#process-management)
- [System Requirements](#system-requirements-1)
- [Required Packages](#required-packages)
- [Development Mode](#development-mode)
- [Production Mode](#production-mode)
- [Testing Mode](#testing-mode)
- [Script Issues](#script-issues)
- [TTS Application Issues](#tts-application-issues)
- [Start Services](#start-services)
- [Stop Services](#stop-services-1)
- [Check Status](#check-status)
- [Working Indicators](#success-indicators)
- [Service Management Workflow](#workflow)
- [Verified Features](#current-status)

---

## 📜 **Scripts Overview** {#scripts-overview}

### **start_tts_services.ps1** {#start_tts_servicesps1}
**Purpose**: Start TTS application services with automatic configuration
**Features**:
- Automatic service detection and startup
- Port management and conflict resolution
- Error handling and logging
- Background process management

### **stop_tts_services.ps1** {#stop_tts_servicesps1}
**Purpose**: Stop TTS application services and clean up processes
**Features**:
- Graceful service shutdown
- Process cleanup and resource management
- Port release and cleanup
- Log file management

---

## 🚀 **Quick Start** {#quick-start}

### **Start Services (Default)** {#start-services-default}
```powershell
# Start all TTS services
.\start_tts_services.ps1

# Expected output:
# 🚀 Starting TTS Storytelling Services...
# ✅ Web interface started on http://localhost:3003
# ✅ API server started on http://localhost:8000
# ✅ All services running successfully
```

### **Start Specific Interface** {#start-specific-interface}
```powershell
# Start only web interface
.\start_tts_services.ps1 -WebOnly

# Start only API server
.\start_tts_services.ps1 -APIOnly

# Start with custom port
.\start_tts_services.ps1 -Port 8080
```

### **Stop Services** {#stop-services}
```powershell
# Stop all TTS services
.\stop_tts_services.ps1

# Expected output:
# 🛑 Stopping TTS Storytelling Services...
# ✅ Web interface stopped
# ✅ API server stopped
# ✅ All services stopped successfully
```

---

## ⚙️ **Features** {#features}

### **Service Management** {#service-management}
- **Automatic Startup**: Detects and starts required services
- **Port Management**: Handles port conflicts automatically
- **Process Monitoring**: Real-time status monitoring
- **Graceful Shutdown**: Proper cleanup and resource management

### **Error Handling** {#error-handling}
- **Comprehensive Logging**: Detailed error and status logs
- **Retry Mechanisms**: Automatic retry for failed startups
- **Fallback Options**: Alternative configurations if primary fails
- **Cleanup Procedures**: Proper cleanup on errors

---

## 🌐 **Web Interfaces** {#web-interfaces}

### **Default URLs (Port 3003)** {#default-urls-port-3003}
- **Main Interface**: http://localhost:3003
- **API Documentation**: http://localhost:3003/docs
- **Health Check**: http://localhost:3003/health
- **Status Page**: http://localhost:3003/status

### **API Endpoints** {#api-endpoints}
- **Generate Speech**: POST http://localhost:3003/api/generate-speech
- **List Voices**: GET http://localhost:3003/api/voices
- **List Languages**: GET http://localhost:3003/api/languages
- **Health Check**: GET http://localhost:3003/api/health

---

## 📊 **Monitoring** {#monitoring}

### **Real-time Status** {#real-time-status}
```powershell
# Check service status
Get-Process | Where-Object {$_.ProcessName -like "*python*"}

# Check port usage
netstat -an | findstr ":3003\|:8000"

# Check service logs
Get-Content logs/tts_services.log -Tail 20
```

### **Log Files** {#log-files}
- **Service Logs**: `logs/tts_services.log`
- **Error Logs**: `logs/errors.log`
- **Access Logs**: `logs/access.log`
- **Performance Logs**: `logs/performance.log`

---

## 🐛 **Troubleshooting** {#troubleshooting}

### **Common Issues** {#common-issues}

#### **Issue 1: Port Already in Use**
```powershell
# Check what's using the port
netstat -ano | findstr ":3003"

# Kill the process using the port
taskkill /PID <PID> /F

# Restart services
.\start_tts_services.ps1
```

#### **Issue 2: Python Process Not Starting**
```powershell
# Check Python installation
python --version

# Check virtual environment
.\venv\Scripts\Activate.ps1

# Check dependencies
pip list | findstr "fastapi\|uvicorn"
```

#### **Issue 3: Permission Denied**
```powershell
# Run as administrator
Start-Process PowerShell -Verb RunAs

# Or modify execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### **Manual Cleanup** {#manual-cleanup}
```powershell
# Stop all Python processes
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force

# Clear port usage
netstat -ano | findstr ":3003\|:8000" | ForEach-Object {
    $parts = $_ -split '\s+'
    if ($parts.Length -gt 4) {
        taskkill /PID $parts[4] /F
    }
}

# Clean up log files
Remove-Item logs/*.log -ErrorAction SilentlyContinue
```

---

## 🔒 **Security Notes** {#security-notes}

### **Network Access** {#network-access}
- **Local Access Only**: Services run on localhost by default
- **No External Access**: No external network exposure
- **Firewall Friendly**: Uses standard HTTP ports
- **Secure by Default**: No sensitive data exposure

### **Process Management** {#process-management}
- **Isolated Processes**: Each service runs in separate process
- **Resource Limits**: Automatic memory and CPU management
- **Clean Shutdown**: Proper resource cleanup
- **Error Isolation**: Failures don't affect other services

---

## 📋 **Requirements** {#requirements}

### **System Requirements** {#system-requirements-1}
- **OS**: Windows 10/11
- **PowerShell**: 5.1 or higher
- **Python**: 3.8 or higher
- **Memory**: 4GB RAM minimum
- **Storage**: 5GB free space

### **Required Packages** {#required-packages}
```powershell
# Install required Python packages
pip install fastapi uvicorn python-multipart

# Install TTS dependencies
pip install -r requirements.txt

# Install PowerShell modules (if needed)
Install-Module -Name PSScriptAnalyzer -Force
```

---

## 💡 **Usage Examples** {#usage-examples}

### **Development Mode** {#development-mode}
```powershell
# Start in development mode with auto-reload
.\start_tts_services.ps1 -DevMode

# Check development logs
Get-Content logs/dev.log -Tail 50
```

### **Production Mode** {#production-mode}
```powershell
# Start in production mode
.\start_tts_services.ps1 -Production

# Monitor production logs
Get-Content logs/production.log -Tail 100
```

### **Testing Mode** {#testing-mode}
```powershell
# Start in testing mode
.\start_tts_services.ps1 -TestMode

# Run tests
python tests/run_all_tests.py
```

---

## 🆘 **Support** {#support}

### **Script Issues** {#script-issues}
- **Check Logs**: Review `logs/tts_services.log`
- **Verify Permissions**: Ensure PowerShell execution policy allows scripts
- **Check Dependencies**: Verify Python and required packages are installed
- **Restart Services**: Use stop and start scripts to restart

### **TTS Application Issues** {#tts-application-issues}
- **Check Application Logs**: Review application-specific logs
- **Verify Configuration**: Check configuration files
- **Test Individual Components**: Test TTS engines separately
- **Update Dependencies**: Ensure all packages are up to date

---

## ⚡ **Quick Commands** {#quick-commands}

### **Start Services** {#start-services}
```powershell
# Quick start
.\start_tts_services.ps1

# Start with custom port
.\start_tts_services.ps1 -Port 8080

# Start in background
Start-Process PowerShell -ArgumentList "-File", "start_tts_services.ps1" -WindowStyle Hidden
```

### **Stop Services** {#stop-services-1}
```powershell
# Quick stop
.\stop_tts_services.ps1

# Force stop
.\stop_tts_services.ps1 -Force

# Stop specific service
.\stop_tts_services.ps1 -Service Web
```

### **Check Status** {#check-status}
```powershell
# Check if services are running
Get-Process | Where-Object {$_.ProcessName -like "*python*"}

# Check port usage
netstat -an | findstr ":3003\|:8000"

# Check service health
Invoke-RestMethod -Uri "http://localhost:3003/health"
```

---

## ✅ **Success Indicators** {#success-indicators}

### **Working Indicators** {#working-indicators}
- ✅ **Web Interface**: http://localhost:3003 loads successfully
- ✅ **API Server**: http://localhost:8000 responds to health check
- ✅ **Processes**: Python processes visible in Task Manager
- ✅ **Ports**: Ports 3003 and 8000 are in use
- ✅ **Logs**: Log files are being created and updated
- ✅ **No Errors**: No error messages in console or logs

---

## 🔄 **Workflow** {#workflow}

### **Service Management Workflow** {#workflow}
1. **Start Services**: Run `start_tts_services.ps1`
2. **Verify Startup**: Check web interface and API endpoints
3. **Monitor Logs**: Watch log files for any issues
4. **Use Application**: Access TTS features via web interface
5. **Stop Services**: Run `stop_tts_services.ps1` when done
6. **Cleanup**: Verify all processes are stopped

---

## 📊 **Current Status** {#current-status}

### **Verified Features** {#verified-features}
- ✅ **Service Startup**: Automatic detection and startup
- ✅ **Port Management**: Conflict resolution and port allocation
- ✅ **Error Handling**: Comprehensive error logging and recovery
- ✅ **Process Management**: Proper process lifecycle management
- ✅ **Web Interface**: FastAPI web interface on port 3003
- ✅ **API Server**: RESTful API server on port 8000
- ✅ **Health Checks**: Health monitoring and status endpoints
- ✅ **Logging**: Comprehensive logging system
- ✅ **Cleanup**: Proper resource cleanup on shutdown

---

**Last Updated:** 2025-02-08  
**Scripts Version:** 2.0.0  
**Maintained By:** DevOps Team 