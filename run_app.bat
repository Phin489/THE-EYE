@echo off
setlocal enabledelayedexpansion

REM The Eye - Application Launcher Batch File
REM This file launches The Eye application directly

REM Get the directory where this script is located
set "APP_DIR=%~dp0"

REM Change to app directory
cd /d "%APP_DIR%"

REM Check if virtual environment exists
if not exist ".venv" (
    echo.
    echo [ERROR] Virtual environment not found!
    echo.
    echo Please run install.bat first to set up the application.
    echo.
    pause
    exit /b 1
)

REM Check if Python executable exists
if not exist ".venv\Scripts\python.exe" (
    echo.
    echo [ERROR] Virtual environment Python not found!
    echo.
    echo Please run install.bat again to repair the installation.
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment and run the app
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to activate virtual environment
    echo.
    pause
    exit /b 1
)

REM Check if Home.py exists
if not exist "Home.py" (
    echo.
    echo [ERROR] Home.py not found!
    echo.
    echo Make sure you are running this from the correct directory.
    echo.
    pause
    exit /b 1
)

REM Launch Streamlit
echo.
echo Starting The Eye - Real-Time Theft Detection System...
echo.
echo Your browser will open automatically at http://localhost:8501
echo.
echo Press CTRL+C to stop the application.
echo.

python -m streamlit run Home.py --logger.level=warning --client.showErrorDetails=false --client.toolbarMode=minimal

if errorlevel 1 (
    echo.
    echo [ERROR] Application failed to start
    echo.
    echo This may be due to:
    echo - Missing dependencies (run install.bat)
    echo - Port 8501 already in use
    echo - Missing model file (yolo11n.pt)
    echo.
)

REM Deactivate on exit
deactivate

pause
