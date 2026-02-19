@echo off
setlocal enabledelayedexpansion

echo ========================================
echo The Eye - Phase 1 Installation Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python 3.7+ from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

REM Display Python version
echo [INFO] Python found:
python --version
echo.

echo [1/5] Creating virtual environment...
py -m venv .venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    echo Make sure Python is installed and in PATH
    pause
    exit /b 1
)
echo ✓ Virtual environment created

echo [2/5] Activating virtual environment...
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated

echo [3/5] Upgrading pip...
python -m pip install --upgrade pip --quiet
if errorlevel 1 (
    echo WARNING: Failed to upgrade pip (may still continue)
)
echo ✓ Pip upgraded

echo [4/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    echo Check your internet connection and try again
    pause
    exit /b 1
)
echo ✓ Dependencies installed

echo [5/5] Creating desktop shortcut...
set "desktop=%USERPROFILE%\Desktop"
set "script_path=%cd%\launcher.py"
set "venv_python=%cd%\.venv\Scripts\python.exe"

REM Verify shortcut path exists
if not exist "%venv_python%" (
    echo ERROR: Virtual environment Python not found at %venv_python%
    pause
    exit /b 1
)

REM Create VBScript to make shortcut
(
    echo Set oWS = WScript.CreateObject("WScript.Shell"^)
    echo sLinkFile = "%desktop%\The Eye.lnk"
    echo Set oLink = oWS.CreateShortcut(sLinkFile^)
    echo oLink.TargetPath = "%venv_python%"
    echo oLink.Arguments = "%script_path%"
    echo oLink.WorkingDirectory = "%cd%"
    echo oLink.Description = "The Eye - Real-Time Theft Detection System"
    echo oLink.IconLocation = "%venv_python%"
    echo oLink.Save
) > create_shortcut.vbs

cscript create_shortcut.vbs
del create_shortcut.vbs

if exist "%desktop%\The Eye.lnk" (
    echo ✓ Desktop shortcut created
) else (
    echo WARNING: Desktop shortcut may not have been created
)

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo ✅ The Eye is ready to use!
echo.
echo 🎯 Quick Start Options:
echo 1. RECOMMENDED: Click "The Eye" shortcut on your Desktop
echo 2. OR run: run_app.bat
echo 3. OR run: launcher.py
echo 4. OR run: streamlit run Home.py
echo.
echo 📹 Features:
echo  - Real-time YOLOv11 detection
echo  - Multi-camera support
echo  - 10-second video evidence capture
echo  - WhatsApp alert notifications
echo.
echo 🔧 Troubleshooting:
echo - If app doesn't start, check that python is in PATH
echo - Make sure you have internet for first run (model download)
echo - Port 8501 must be available
echo.
pause

