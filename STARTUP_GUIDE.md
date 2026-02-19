# The Eye - System Startup Guide

## Quick Start ⚡

### Option 1: Desktop Icon (Recommended)
1. Look for **"The Eye"** shortcut on your Desktop
2. Double-click it
3. Wait 10-15 seconds for the app to start
4. Your browser will open automatically
5. 🎥 **NEW:** System automatically detects your cameras!

### Option 2: Batch Files
1. **install.bat** - Run this FIRST if you just downloaded/installed the app
2. **run_app.bat** - Run this to start the app (after installation)
3. **verify_startup.bat** - Run this if you're having issues

### Option 3: Command Line
```bash
python launcher.py
```

Or:
```bash
streamlit run Home.py
```

### Test Your Cameras (NEW!)
```bash
python camera_demo.py
```
Interactive demos for all camera features!

---

## Installation ⚙️

### New Installation
1. Double-click **install.bat**
2. Wait for installation to complete (5-15 minutes depending on internet)
3. A desktop icon "The Eye" will be created automatically
4. Click the icon to start the app

### If Already Installed
- Just double-click **The Eye** desktop icon

---

## Troubleshooting 🔧

### App Won't Start

**Step 1: Verify System**
```bash
verify_startup.bat
```

**Step 2: Check Common Issues**

| Issue | Solution |
|-------|----------|
| "Virtual environment not found" | Run `install.bat` again |
| "No module named streamlit" | Run `install.bat` to reinstall dependencies |
| "Port 8501 already in use" | Close other browser instances or wait a moment |
| "yolo11n.pt not found" | It will auto-download (250 MB) on first run |
| Python not found in PATH | Reinstall Python 3.7+ with "Add to PATH" checked |

**Step 3: Repair Installation**
```bash
install.bat
```

**Step 4: Clean Reinstall**
1. Delete the `.venv` folder
2. Run `install.bat` again

---

## System Requirements

- **Python**: 3.7 or higher
- **Memory**: 4 GB minimum (8 GB recommended)
- **Storage**: 2 GB minimum (for models and videos)
- **GPU**: Optional (uses CPU if not available, slower)
- **Internet**: Required for first run (model download ~250 MB)

---

## Files Overview

| File | Purpose |
|------|---------|
| `launcher.py` | Main application launcher with environment checks |
| `Home.py` | Streamlit dashboard interface |
| `detection.py` | YOLOv11 detection engine |
| `whatsapp_service.py` | WhatsApp notification service |
| `install.bat` | Automated installation script |
| `run_app.bat` | Quick launcher batch file |
| `verify_startup.bat` | System verification |
| `.venv/` | Virtual environment (created by install.bat) |

---

## What Happens on Startup

1. **Environment Check** (launcher.py)
   - Verifies Python version
   - Checks for required modules
   - Validates file structure

2. **Initialization** (Home.py)
   - Sets up Streamlit interface
   - Loads configuration

3. **Model Loading** (detection.py)
   - Loads YOLOv11 model
   - Auto-downloads if needed (~250 MB, one-time)
   - Optimizes for inference

4. **Services Initialize**
   - Starts detection engine
   - Prepares WhatsApp service
   - Opens dashboard at http://localhost:8501

---

## Port 8501

The app runs on `http://localhost:8501`

If port 8501 is already in use:
- Close other Streamlit sessions
- Change port in `.streamlit/config.toml` (advanced)
- Wait a few seconds and try again

---

## First Run Notes

- **First launch may take 1-2 minutes** (downloading model)
- **Model file (~250 MB)** will be saved in the app directory
- **Subsequent launches** are much faster (5-10 seconds)
- **Browser opens automatically** - if not, visit http://localhost:8501

---

## Still Having Issues?

Run the verification script:
```bash
verify_startup.bat
```

You'll get detailed diagnostics about what's wrong and how to fix it.

---

## Contact & Support

- 📖 Check QUICK_START.md
- 🔍 Check PROJECT_SUMMARY.md
- 🚀 Check DEPLOYMENT.md if deploying to production
