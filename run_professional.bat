@echo off
REM The Eye - Professional Edition Launcher
REM Real-Time Multi-Camera Detection System

setlocal enabledelayedexpansion

echo.
echo ================================================
echo    THE EYE - Professional Detection System
echo    Real-Time Multi-Camera Surveillance
echo ================================================
echo.
echo Version: 2.0
echo Status: Enterprise Grade
echo GUI: Professional Native Tkinter
echo.

REM Activate virtual environment
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else (
    echo Creating Python virtual environment...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    echo Virtual environment created
)

REM Run the professional application
echo.
echo 🚀 Launching THE EYE Professional Edition v2.0...
echo.
.venv\Scripts\python.exe TheEye_Professional.py

if errorlevel 1 (
    echo.
    echo ❌ Application Error
    echo.
    pause
)
