# 🚀 TTS Application Service Management

**Last Updated:** 2025-02-08  
**Version:** 2.0.0

---

## 📋 **Table of Contents**

- [Overview](#overview)
- [Service Architecture](#service-architecture)
- [Quick Start](#quick-start)
- [Scripts Overview](#scripts-overview)
- [Detailed Usage](#detailed-usage)
- [Troubleshooting](#troubleshooting)
- [Advanced Configuration](#advanced-configuration)

---

## 🎯 **Overview**

The TTS Application includes comprehensive PowerShell scripts for intelligent service management, ensuring all required services are running and healthy. The scripts provide:

- **Smart Service Detection**: Automatically detects if services are already running
- **Health Monitoring**: Continuous health checks with automatic recovery
- **Port Management**: Intelligent port conflict resolution
- **Graceful Recovery**: Automatic restart of failed services
- **Process Cleanup**: Comprehensive cleanup of stuck processes

---

## 🏗️ **Service Architecture**

### **Service Components**

```
┌─────────────────────────────────────────────────────────────┐
│                    TTS Application                        │
├─────────────────────────────────────────────────────────────┤
│  🎙️ Core TTS Engine (Coqui TTS, gTTS, pyttsx3)          │
│  🔊 Audio Processing (Librosa, NumPy)                     │
│  🎭 Voice Customization (Gender, Age, Style)             │
│  🌐 Web Interfaces (Django + FastAPI)                    │
│  📊 Health Monitoring & Recovery                          │
└─────────────────────────────────────────────────────────────┘
```

### **Port Configuration**

| Service | Default Port | Health Endpoint | Description |
|---------|-------------|-----------------|-------------|
| Django | 8000 | `/api/` | Web interface and API |
| FastAPI | 8001 | `/health` | Modern REST API |
| Core TTS | N/A | N/A | CLI interface |

---

## 🚀 **Quick Start**

### **1. Start All Services**

```powershell
# Start both Django and FastAPI interfaces
.\start_tts_simple.ps1

# Start with custom port
.\start_tts_simple.ps1 -Port 9000

# Start only FastAPI
.\start_tts_simple.ps1 -Interface fastapi -Port 8001
```

### **2. Stop All Services**

```powershell
# Graceful stop
.\stop_tts_services.ps1

# Force stop all Python processes
.\stop_tts_services.ps1 -Force
```

### **3. Check Service Status**

```powershell
# Check if services are running
netstat -ano | findstr ":8000\|:8001"

# Check health endpoints
curl http://localhost:8000/api/
curl http://localhost:8001/health
```

---

## 📜 **Scripts Overview**

### **1. `start_tts_simple.ps1` - Main Startup Script**

**Features:**
- ✅ Intelligent service detection
- ✅ Health monitoring with automatic recovery
- ✅ Port conflict resolution
- ✅ Graceful error handling
- ✅ Comprehensive logging

**Parameters:**
```powershell
param(
    [ValidateSet('django', 'fastapi', 'both')]
    [string]$Interface = 'both',
    
    [int]$Port = 8000,
    
    [int]$HealthCheckInterval = 30
)
```

**Usage Examples:**
```powershell
# Start both interfaces on default ports
.\start_tts_simple.ps1

# Start only Django on port 8000
.\start_tts_simple.ps1 -Interface django -Port 8000

# Start only FastAPI on port 8001
.\start_tts_simple.ps1 -Interface fastapi -Port 8001

# Start both with custom health check interval
.\start_tts_simple.ps1 -Interface both -Port 8000 -HealthCheckInterval 15
```

### **2. `start_tts_comprehensive.ps1` - Advanced Startup Script**

**Features:**
- ✅ All features from simple script
- ✅ Advanced process detection
- ✅ Retry mechanisms with configurable attempts
- ✅ Background health monitoring
- ✅ Detailed service status reporting
- ✅ Multiple log levels

**Parameters:**
```powershell
param(
    [ValidateSet('django', 'fastapi', 'both', 'all')]
    [string]$Interface = 'both',
    
    [int]$Port = 8000,
    
    [int]$HealthCheckInterval = 30,
    
    [int]$MaxRetries = 3,
    
    [ValidateSet('Info', 'Warning', 'Error', 'Debug')]
    [string]$LogLevel = 'Info'
)
```

### **3. `stop_tts_services.ps1` - Service Stopper**

**Features:**
- ✅ Graceful service shutdown
- ✅ Port-based process cleanup
- ✅ PID file management
- ✅ Force stop option
- ✅ Comprehensive cleanup

**Parameters:**
```powershell
param(
    [switch]$Force
)
```

---

## 🔧 **Detailed Usage**

### **Service Management Workflow**

#### **1. Pre-Startup Checks**

The scripts automatically perform these checks:

```powershell
# Check virtual environment
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Log "Virtual environment not found" -Level Error
    exit 1
}

# Activate virtual environment
& "venv\Scripts\Activate.ps1"

# Check dependencies
python -m pip install -r requirements.txt --quiet
```

#### **2. Service Startup Process**

For each service, the script:

1. **Checks if already running**
2. **Tests health of existing service**
3. **Frees port if in use**
4. **Starts service with proper arguments**
5. **Waits for health check to pass**
6. **Retries on failure**

#### **3. Health Monitoring**

Continuous monitoring includes:

- **Health endpoint checks** every 30 seconds
- **Process status monitoring**
- **Automatic restart on failure**
- **Logging of all events**

### **Service Configuration**

#### **Django Service**
```powershell
'Django' = @{
    Name = 'Django Web Interface'
    Script = 'web_interface\start_django.py'
    Port = $Port
    HealthEndpoint = "http://localhost:$Port/api/"
    StartupTimeout = 30
}
```

#### **FastAPI Service**
```powershell
'FastAPI' = @{
    Name = 'FastAPI Web Interface'
    Script = 'web_interface\start_fastapi.py'
    Port = $Port + 1
    HealthEndpoint = "http://localhost:$($Port + 1)/health"
    StartupTimeout = 30
}
```

---

## 🔍 **Troubleshooting**

### **Common Issues**

#### **1. Port Already in Use**

**Symptoms:**
```
Port 8000 is in use, attempting to free it...
```

**Solutions:**
```powershell
# Check what's using the port
netstat -ano | findstr ":8000"

# Stop the process manually
taskkill /F /PID <PID>

# Or use the stop script
.\stop_tts_services.ps1
```

#### **2. Service Won't Start**

**Symptoms:**
```
Failed to start Django Web Interface
```

**Solutions:**
```powershell
# Check logs
Get-Content logs\tts_service_manager.log

# Check virtual environment
.\venv\Scripts\Activate.ps1
python --version

# Check dependencies
python -m pip list

# Try manual start
cd web_interface
python start_django.py 8000
```

#### **3. Health Check Failures**

**Symptoms:**
```
Health check failed for Django Web Interface
```

**Solutions:**
```powershell
# Test health endpoint manually
curl http://localhost:8000/api/

# Check if service is responding
Invoke-WebRequest -Uri "http://localhost:8000/api/" -Method GET

# Restart service
.\stop_tts_services.ps1
.\start_tts_simple.ps1
```

#### **4. Virtual Environment Issues**

**Symptoms:**
```
Virtual environment not found
```

**Solutions:**
```powershell
# Create virtual environment
python -m venv venv

# Activate manually
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### **Debug Mode**

Enable detailed logging:

```powershell
# Use comprehensive script with debug logging
.\start_tts_comprehensive.ps1 -LogLevel Debug

# Check detailed logs
Get-Content logs\tts_service_manager.log | Select-String "DEBUG"
```

---

## ⚙️ **Advanced Configuration**

### **Custom Service Configuration**

Create a custom service configuration:

```powershell
# Edit the Services hashtable in the script
$Services = @{
    'CustomService' = @{
        Name = 'Custom TTS Service'
        Script = 'path\to\custom\script.py'
        Port = 9000
        HealthEndpoint = "http://localhost:9000/health"
        StartupTimeout = 45
    }
}
```

### **Environment Variables**

Set environment variables for custom configuration:

```powershell
# Set custom ports
$env:TTS_DJANGO_PORT = "8000"
$env:TTS_FASTAPI_PORT = "8001"

# Set health check interval
$env:TTS_HEALTH_CHECK_INTERVAL = "15"

# Run with custom settings
.\start_tts_simple.ps1
```

### **Logging Configuration**

Customize logging behavior:

```powershell
# Set log level
$env:TTS_LOG_LEVEL = "Debug"

# Set log file location
$env:TTS_LOG_FILE = "custom_logs\tts.log"

# Run with custom logging
.\start_tts_comprehensive.ps1 -LogLevel Debug
```

### **Service Monitoring**

Set up external monitoring:

```powershell
# Monitor service health
while ($true) {
    $djangoHealth = Invoke-WebRequest -Uri "http://localhost:8000/api/" -ErrorAction SilentlyContinue
    $fastapiHealth = Invoke-WebRequest -Uri "http://localhost:8001/health" -ErrorAction SilentlyContinue
    
    if ($djangoHealth.StatusCode -eq 200 -and $fastapiHealth.StatusCode -eq 200) {
        Write-Host "All services healthy" -ForegroundColor Green
    } else {
        Write-Host "Service health check failed" -ForegroundColor Red
    }
    
    Start-Sleep -Seconds 60
}
```

---

## 📊 **Monitoring & Metrics**

### **Service Status Dashboard**

Access service status through:

- **Django Admin**: http://localhost:8000/admin/
- **FastAPI Docs**: http://localhost:8001/docs
- **Health Endpoints**: 
  - Django: http://localhost:8000/api/
  - FastAPI: http://localhost:8001/health

### **Log Files**

Monitor service activity through logs:

```powershell
# View real-time logs
Get-Content logs\tts_service_manager.log -Wait

# Filter by level
Get-Content logs\tts_service_manager.log | Select-String "ERROR"

# View recent activity
Get-Content logs\tts_service_manager.log | Select-Object -Last 50
```

### **Process Monitoring**

Monitor running processes:

```powershell
# List all TTS processes
Get-Process | Where-Object { 
    $_.ProcessName -eq "python" -and 
    $_.CommandLine -like "*tts*" 
}

# Monitor resource usage
Get-Process python | Select-Object Id, ProcessName, CPU, WorkingSet
```

---

## 🔒 **Security Considerations**

### **Port Security**

- **Default ports**: 8000, 8001 (configurable)
- **Local access only**: Services bind to localhost
- **No external access**: Firewall blocks external connections

### **Process Isolation**

- **Virtual environment**: Isolated Python environment
- **Process separation**: Each service runs independently
- **Graceful shutdown**: Proper cleanup on exit

### **Logging Security**

- **No sensitive data**: Logs don't contain passwords or keys
- **Local storage**: Logs stored locally only
- **Rotation**: Log files can be rotated for space management

---

## 📈 **Performance Optimization**

### **Resource Management**

```powershell
# Monitor memory usage
Get-Process python | Measure-Object WorkingSet -Sum

# Monitor CPU usage
Get-Process python | Select-Object Id, ProcessName, CPU

# Set process priority
Get-Process python | ForEach-Object { 
    $_.PriorityClass = "BelowNormal" 
}
```

### **Startup Optimization**

```powershell
# Parallel service startup
$jobs = @()
$services = @('Django', 'FastAPI')

foreach ($service in $services) {
    $jobs += Start-Job -ScriptBlock {
        param($serviceName, $scriptPath, $port)
        # Start service logic
    } -ArgumentList $service, $scriptPath, $port
}

# Wait for all services
Wait-Job $jobs
```

---

## 🚨 **Emergency Procedures**

### **Force Stop All Services**

```powershell
# Emergency stop
.\stop_tts_services.ps1 -Force

# Kill all Python processes
Get-Process python | Stop-Process -Force

# Clear all ports
netstat -ano | findstr ":8000\|:8001" | ForEach-Object {
    $pid = ($_ -split '\s+')[4]
    Stop-Process -Id $pid -Force
}
```

### **Service Recovery**

```powershell
# Complete restart
.\stop_tts_services.ps1
Start-Sleep -Seconds 5
.\start_tts_simple.ps1

# Individual service restart
# Stop specific service
Stop-ProcessByPort -Port 8000

# Start specific service
Start-Service -ServiceConfig $Services['Django']
```

---

**Last Updated:** 2025-02-08  
**Version:** 2.0.0  
**Maintained By:** TTS Development Team 