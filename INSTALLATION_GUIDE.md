# 🚀 The Eye - Installation & Setup Guide

## ⚡ Quick Start (3 Steps)

### Step 1: Install
```bash
install.bat
```
Just double-click the file and follow the prompts.

### Step 2: Desktop Icon
After installation, you'll automatically get a **"The Eye"** shortcut on your desktop.

### Step 3: Launch
Double-click the **"The Eye"** desktop icon to start the application!

---

## 📋 What Happens During Installation

1. **Python Environment** - Creates isolated Python environment
2. **Dependencies** - Installs all required packages (YOLOv11, Streamlit, Twilio, etc.)
3. **Desktop Icon** - Creates shortcut for easy one-click launching
4. **Configuration** - Sets up app ready for first-time use

---

## 🎯 First-Time Setup (In-App Wizard)

When you launch the app for the first time:

1. **Welcome Screen** - Professional onboarding
2. **System Check** - Verifies camera and dependencies
3. **Configuration** - Choose detection mode and settings
4. **Verification** - Confirms everything is working
5. **Ready to Go!** - Start monitoring immediately

### Setup Options:

**Detection Mode:**
- Single Camera: Monitor one feed
- Multiple Cameras: Monitor many simultaneously

**WhatsApp Alerts:**
- Optional but recommended
- Get instant notifications with 10-second video evidence
- Works with Twilio (free tier available)

**Detection Sensitivity:**
- Confidence Threshold: Higher = fewer false alarms
- Alert Cooldown: Wait time between alerts

---

## 📱 WhatsApp Setup (Optional)

To enable video evidence alerts:

1. Create free Twilio account at https://www.twilio.com/
2. Get WhatsApp-enabled phone number
3. Enter your phone number in setup wizard
4. Alerts will include 10-second video evidence

---

## 🖥️ Desktop Icon Details

**Icon Name:** The Eye
**Type:** Application Shortcut
**Location:** C:\Users\[YourName]\Desktop\The Eye.lnk
**Target:** Python launcher for Home.py

**To Launch:**
- Double-click the icon on your desktop
- Application opens in your default browser
- Professional dashboard appears immediately

---

## 🔧 Alternative Launch Methods

### Method 1: Desktop Icon (Recommended)
```
Double-click "The Eye" on your Desktop
```

### Method 2: Batch File
```
Double-click run_app.bat in THE EYE folder
```

### Method 3: Command Line
```cmd
cd C:\Users\user 2\Desktop\THE EYE
.venv\Scripts\activate
streamlit run Home.py
```

---

## ⚙️ System Requirements

- **OS:** Windows 7 or later
- **Python:** 3.8 or higher (included)  
- **RAM:** 4GB minimum (8GB recommended)
- **Camera:** USB webcam or IP camera
- **Internet:** For WhatsApp alerts

---

## 📸 Supported Cameras

### USB Webcams
- Plug and play
- Automatic detection
- Works immediately

### IP Cameras (CCTV)
- HTTP/HTTPS network streams
- Hikvision, Dahua, generic IP cameras
- Enter stream URL in settings

### Multiple Cameras
- Add as many as your system can handle
- Individual detection tracking
- Grid view dashboard

---

## 🆘 Troubleshooting

### Desktop Icon Not Created?
1. Navigate to THE EYE folder
2. Double-click `run_app.bat`
3. Or manually create shortcut to `launcher.py`

### Camera Not Detected?
1. Check USB connection
2. Ensure camera drivers are installed
3. Try different USB port
4. Test in Windows Settings > Camera

### Installation Failed?
1. Ensure Python 3.8+ is installed
2. Check internet connection
3. Run as Administrator
4. Delete `.venv` folder and retry

### App Won't Start?
1. Verify virtual environment is created
2. Check all dependencies installed: `pip list`
3. Reinstall missing packages
4. Check browser console for errors (F12)

---

## 📊 Dashboard Features

### Professional Interface
- Real-time detection feed
- Color-coded alerts (green=normal, red=suspicious)
- FPS counter and performance metrics
- Historical detection statistics

### Multi-Camera Management
- Add/remove cameras dynamically
- Individual alert settings per camera
- Grid view display
- Per-camera detection tracking

### 10-Second Video Evidence
- Automatic capture on detection
- Sent with WhatsApp alerts
- Timestamped for investigation
- MP4 format for universal playback

---

## 📞 Support & More Information

**GitHub Repository:**
https://github.com/yourusername/the-eye

**Configuration File:**
- Location: `.eye_config.json`
- Stores your setup preferences
- Auto-created on first run

**Log File:**
- Check browser console for debugging
- F12 in browser to view developer tools

---

## ✅ Verification Checklist

After installation, verify:

- [ ] Desktop icon "The Eye" exists
- [ ] Icon launches application
- [ ] Browser opens to http://localhost:8501
- [ ] Professional dashboard loads
- [ ] Setup wizard appears on first run
- [ ] Camera is detected
- [ ] Settings can be saved
- [ ] App is ready for monitoring

---

## 🚀 You're All Set!

Your system is now ready for professional theft detection monitoring. 

**Next Steps:**
1. Configure your cameras
2. Set up WhatsApp alerts (optional)
3. Adjust detection sensitivity
4. Start monitoring!

For each detection, you'll receive:
- ✅ Real-time visual alert
- 📹 10-second video evidence
- 📱 WhatsApp notification
- 📊 Detection statistics

**Happy Monitoring! 👁️**
