@echo off
echo Starting TTS FastAPI Service on port 3004
echo.

REM Set default port
set PORT=3004

REM Check for custom port argument
if not "%~1"=="" (
    set PORT=%~1
)

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
    echo Virtual environment activated.
) else (
    echo WARNING: Virtual environment not found. Using system Python.
)

REM Change to web_interface directory
cd web_interface

REM Start FastAPI server
echo Starting FastAPI service on port %PORT%...
echo.
python start_fastapi.py %PORT%

REM Handle exit
echo.
echo FastAPI service stopped.
pause