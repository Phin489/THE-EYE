@echo off
REM The Eye - Standalone Application Launcher
REM No Streamlit - Native Desktop Application with Built-in Tkinter GUI

setlocal enabledelayedexpansion

echo.
echo ========================================
echo THE EYE - Standalone Desktop Application
echo Real-Time Theft Detection System
echo ========================================
echo No Streamlit - Native Tkinter GUI - Pure Python!
echo.

REM Activate virtual environment
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else (
    echo Virtual environment not found. Creating...
    python -m venv .venv
    call .venv\Scripts\activate.bat
)

REM Run the standalone application
echo.
echo 🚀 Launching The Eye Standalone Application...
echo.
.venv\Scripts\python.exe TheEye_Standalone.py

if errorlevel 1 (
    echo.
    echo ❌ Application Error
    pause
)
