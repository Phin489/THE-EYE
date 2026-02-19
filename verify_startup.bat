@echo off
REM The Eye - Startup Verification Script Wrapper

setlocal enabledelayedexpansion

echo ========================================
echo The Eye - Startup Verification
echo ========================================
echo.

REM Check if virtual environment exists
if not exist ".venv" (
    echo [INFO] Virtual environment not found
    echo Please run install.bat first
    echo.
    pause
    exit /b 1
)

REM Run verification script
call .venv\Scripts\activate.bat
python verify_startup.py

if errorlevel 1 (
    echo.
    echo [ERROR] Verification failed
    echo Run install.bat to fix issues
)

pause
