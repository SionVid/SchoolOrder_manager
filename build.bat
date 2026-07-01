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

echo Building executable...
%PY_CMD% launcher.py build
pause
