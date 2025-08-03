@echo off
REM TTS Storytelling Application Startup Script (Batch Version)
REM Automatically starts the TTS application and web interface

setlocal enabledelayedexpansion

REM Configuration
set PORT=3003
set INTERFACE=both

REM Parse command line arguments
if "%1"=="" goto :default_port
set PORT=%1
:default_port

if "%2"=="" goto :default_interface
set INTERFACE=%2
:default_interface

echo Starting TTS Services on port %PORT% with interface %INTERFACE%

REM Change to project root directory
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment with Python 3.10...
    python -m venv venv
    if errorlevel 1 (
        echo Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Failed to activate virtual environment
    pause
    exit /b 1
)

REM Check Python version
echo Checking Python version...
python --version
if errorlevel 1 (
    echo Failed to check Python version
    pause
    exit /b 1
)

REM Install dependencies
echo Installing/updating dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install dependencies
    pause
    exit /b 1
)

REM Check if web_interface directory exists
if not exist "web_interface" (
    echo Error: web_interface directory not found
    pause
    exit /b 1
)

REM Start services based on interface parameter
if "%INTERFACE%"=="django" goto :start_django
if "%INTERFACE%"=="fastapi" goto :start_fastapi
if "%INTERFACE%"=="both" goto :start_both

echo Invalid interface parameter: %INTERFACE%
echo Valid options: django, fastapi, both
pause
exit /b 1

:start_django
echo Starting Django on port %PORT%...
cd web_interface
start "Django TTS Service" cmd /c "python manage.py runserver 0.0.0.0:%PORT%"
cd ..
goto :display_urls

:start_fastapi
echo Starting FastAPI on port %PORT%...
cd web_interface
start "FastAPI TTS Service" cmd /c "python start_fastapi.py %PORT%"
cd ..
goto :display_urls

:start_both
echo Starting Django on port %PORT%...
cd web_interface
start "Django TTS Service" cmd /c "python manage.py runserver 0.0.0.0:%PORT%"
cd ..

set /a FASTAPI_PORT=%PORT%+1
echo Starting FastAPI on port !FASTAPI_PORT!...
cd web_interface
start "FastAPI TTS Service" cmd /c "python start_fastapi.py !FASTAPI_PORT!"
cd ..

:display_urls
echo.
echo Service URLs:
if "%INTERFACE%"=="django" (
    echo   Django: http://localhost:%PORT%
    echo   Django API: http://localhost:%PORT%/api/
)
if "%INTERFACE%"=="fastapi" (
    echo   FastAPI: http://localhost:%PORT%
    echo   FastAPI Docs: http://localhost:%PORT%/docs
)
if "%INTERFACE%"=="both" (
    echo   Django: http://localhost:%PORT%
    echo   Django API: http://localhost:%PORT%/api/
    echo   FastAPI: http://localhost:!FASTAPI_PORT!
    echo   FastAPI Docs: http://localhost:!FASTAPI_PORT!/docs
)
echo.
echo Services started successfully!
echo Press any key to stop services...
pause >nul

REM Stop services
echo Stopping services...
taskkill /f /im python.exe 2>nul
echo Services stopped
pause 