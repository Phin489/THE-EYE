@echo off
echo ================================================
echo THE EYE - One-Click Installation
echo ================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed!
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo [1/7] Checking Python version...
python --version
echo.

:: Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo [2/7] Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies!
    pause
    exit /b 1
)
echo.

echo [3/7] Initializing database...
python init_database.py
if errorlevel 1 (
    echo WARNING: Database initialization had issues, but continuing...
)
echo.

echo [4/7] Verifying installation...
python -c "import sqlite3; conn = sqlite3.connect('eye.db'); print('Database OK'); conn.close()" 2>nul
if errorlevel 1 (
    echo ERROR: Database verification failed!
    pause
    exit /b 1
)
echo.

echo [5/7] Creating desktop shortcut...

:: Create the VBS script for the shortcut in temp folder
echo Set WshShell = CreateObject("WScript.Shell") > "%TEMP%\create_shortcut.vbs"
echo Set Shortcut = WshShell.CreateShortcut("%USERPROFILE%\Desktop\The Eye.lnk") >> "%TEMP%\create_shortcut.vbs"
echo Shortcut.TargetPath = "cmd.exe" >> "%TEMP%\create_shortcut.vbs"
echo Shortcut.Arguments = "/c streamlit run Home.py" >> "%TEMP%\create_shortcut.vbs"
echo Shortcut.WorkingDirectory = "%SCRIPT_DIR%" >> "%TEMP%\create_shortcut.vbs"
echo Shortcut.Description = "THE EYE - Security Dashboard" >> "%TEMP%\create_shortcut.vbs"
echo Shortcut.IconLocation = "%SYSTEMROOT%\System32\Shell32.dll,77" >> "%TEMP%\create_shortcut.vbs"
echo Shortcut.Save >> "%TEMP%\create_shortcut.vbs"

:: Run the VBS script
cscript //nologo "%TEMP%\create_shortcut.vbs"
del "%TEMP%\create_shortcut.vbs"

echo [6/7] Creating startup script...
echo @echo off > "run_the_eye.bat"
echo cd /d "%%~dp0" >> "run_the_eye.bat"
echo streamlit run Home.py >> "run_the_eye.bat"
echo.

echo [7/7] Installation complete!
echo.
echo ================================================
echo INSTALLATION SUCCESSFUL!
echo ================================================
echo.
echo You can now:
echo   1. Double-click the "The Eye" icon on your Desktop
echo   2. Or run "run_the_eye.bat" from this folder
echo.
echo The dashboard will open in your web browser.
echo.
pause
