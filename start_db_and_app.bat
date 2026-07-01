@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "PY_CMD=py -3"
py -3 --version >nul 2>nul
if errorlevel 1 (
    set "PY_CMD=python"
    python --version >nul 2>nul
    if errorlevel 1 (
        echo Python not found. Please install Python 3 and add it to PATH.
        pause
        exit /b 1
    )
)

echo Running portable setup...
%PY_CMD% portable_setup.py
if errorlevel 1 (
    echo Setup failed. See the instructions above.
    pause
    exit /b 1
)

echo Starting app...
%PY_CMD% launcher.py
pause
