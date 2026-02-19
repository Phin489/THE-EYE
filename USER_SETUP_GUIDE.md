# 👁️ THE EYE - User Setup Guide

**Complete step-by-step guide to get THE EYE up and running - First time to production in 5 minutes**

---

## 📋 Table of Contents

1. [Before You Start (Prerequisites)](#before-you-start)
2. [Step 1: Check Your System](#step-1-check-your-system)
3. [Step 2: Gather Your Equipment](#step-2-gather-your-equipment)
4. [Step 3: Connect Your Cameras](#step-3-connect-your-cameras)
5. [Step 4: Launch THE EYE](#step-4-launch-the-eye)
6. [Step 5: Select Your Cameras](#step-5-select-your-cameras)
7. [Step 6: Configure Settings](#step-6-configure-settings)
8. [Step 7: Start Monitoring](#step-7-start-monitoring)
9. [Step 8: Fine-Tune Performance](#step-8-fine-tune-performance)
10. [Troubleshooting](#troubleshooting)

---

## Before You Start

### ✅ What You Need

**Hardware:**
- Windows 10 or Windows 11 PC/Laptop
- 4GB RAM minimum (8GB+ recommended)
- USB ports (USB 2.0 or USB 3.0)
- USB webcam(s) - any standard USB camera

**Software:**
- Python 3.10+ (already installed on your system)
- THE EYE application (already on your desktop)

**Optional:**
- Good lighting in monitored areas
- Sturdy camera mounts/stands

### ⏱️ Time Required

- **First Time Setup**: 5-10 minutes
- **Daily Operation**: 30 seconds to start
- **Configuration Tweaking**: 5-15 minutes (optional)

---

## Step 1: Check Your System

### What This Does
Verifies your computer has everything needed to run THE EYE.

### How To Do It

**Option A: Quick Check**
1. Open File Manager
2. Navigate to: `C:\Users\[YourUsername]\Desktop\THE EYE`
3. Look for these files (they should be there):
   - ✅ `run_professional.bat`
   - ✅ `TheEye_Professional.py`
   - ✅ `.venv` folder (may appear as a regular folder)

**Option B: Full System Verification (Advanced Users)**
1. Open PowerShell (Windows Command Prompt)
2. Navigate to THE EYE folder:
   ```
   cd "C:\Users\[YourUsername]\Desktop\THE EYE"
   ```
3. Run verification script:
   ```
   .\.venv\Scripts\python.exe verify_startup.py
   ```
4. You should see:
   ```
   ✅ Python interpreter found
   ✅ All required packages installed
   ✅ System ready for deployment
   ```

### If Something Said ❌
- **Missing Python**: Download from python.org, install, then restart
- **Missing packages**: Try running `run_professional.bat` - it auto-installs

---

## Step 2: Gather Your Equipment

### USB Cameras

**Compatible Cameras:**
- USB Webcams (any brand)
- IP cameras with USB bridge
- Built-in laptop camera (if on laptop)
- USB video capture cards with cameras

**Examples of Compatible Cameras:**
- Logitech C920, C922, C930e
- Generic USB webcams from Amazon/eBay
- Security cameras with USB output
- Phone cameras (with USB camera adapter app)

**What NOT To Use:**
- ❌ Network cameras without USB bridge
- ❌ Bluetooth-only cameras
- ❌ Wireless cameras without USB receiver

### Camera Setup Tips

**For Optimal Results:**
- One camera minimum (basic coverage)
- Two cameras recommended (better angles)
- Three+ cameras professional (comprehensive)

**Positioning:**
- Mount at 6-8 feet high for people detection
- Point downward at ~45° angle
- Ensure good lighting in frame
- Avoid pointing at bright windows

---

## Step 3: Connect Your Cameras

### Physical Connection

**Each USB Camera:**

1. **Find an available USB port**
   - Use USB 3.0 ports (blue colored) if available
   - If none available, any USB port works fine

2. **Plug in the camera**
   ```
   Camera USB cord → PC USB Port
   ```

3. **Wait for Windows to recognize it**
   - Should take 2-5 seconds
   - Watch for "New device found" notification (usually silent)

4. **Repeat for each additional camera**

### Check Cameras Are Recognized

**Option A: Visual Check**
- No error messages = cameras recognized ✅

**Option B: Settings Check**
1. Open Windows Settings
2. Go to: Privacy & Security → Camera
3. Look for listed cameras

**Option C: Device Manager Check**
1. Right-click Start button → Device Manager
2. Expand "Cameras"
3. You should see your camera(s) listed

### Troubleshooting Connection

**Camera Not Recognized?**
- Try different USB port
- Try different USB cable
- Restart computer
- Try on different computer (to verify camera works)

**Multiple Cameras Not All Recognized?**
- Don't plug all in at once - plug one at a time
- Wait 3-5 seconds between plugging cameras
- Use different USB ports
- Consider USB hub with its own power supply

---

## Step 4: Launch THE EYE

### Method 1: Double-Click Launcher (Easiest)

1. **Open File Manager**
2. Navigate to: `C:\Users\[YourUsername]\Desktop\THE EYE`
3. Find: `run_professional.bat` (white bat icon)
4. **Double-click it**

### Method 2: Command Line Launch

1. **Open PowerShell** (Windows Start → PowerShell)
2. Type:
   ```
   cd "C:\Users\[Your_Username]\Desktop\THE EYE"
   .\.venv\Scripts\python.exe TheEye_Professional.py
   ```
3. Press Enter

### What Should Happen

**Bootup Sequence:**
```
[2-5 seconds wait]
Model Loading... (showing progress)
✅ YOLO model loaded
✅ Camera detection system ready
[Window appears]
```

### Success = You See Window

**THE EYE Application Window:**
- Black square/rectangle on screen
- Left side panel with controls
- Right side with empty video areas
- Status bar at bottom

### If It Doesn't Start

**Nothing happens?**
- Try Method 2 (Command Line) to see error messages
- See [Troubleshooting](#troubleshooting) section

**Black window appears then closes?**
- Usually a Python error
- Open terminal and check error message
- Screenshot error and reference [Troubleshooting](#troubleshooting)

---

## Step 5: Select Your Cameras

### What This Does
Tells THE EYE which cameras to monitor.

### How To Do It

**The Application Window is Open:**

1. **Look at the LEFT panel** (black area on left side)

2. **Find Camera Checkboxes**
   ```
   📷 CAMERA MANAGEMENT
   ☐ Camera 1
   ☐ Camera 2
   ☐ Camera 3
   ```

3. **Click checkboxes to select cameras**

   **For 1 Camera:**
   ```
   ✓ Camera 1
   ☐ Camera 2
   ☐ Camera 3
   ```

   **For 2 Cameras:**
   ```
   ✓ Camera 1
   ✓ Camera 2
   ☐ Camera 3
   ```

   **For 3+ Cameras:**
   ```
   ✓ Camera 1
   ✓ Camera 2
   ✓ Camera 3
   ```

### Why Multiple Cameras?

**Single Camera:**
- ✅ Easy to set up
- ✅ Works fine for one entrance
- ⚠️ Limited coverage area

**Two Cameras:**
- ✅ Two angles = better protection
- ✅ Catch multiple entrance points
- ✅ Professional coverage

**Three+ Cameras:**
- ✅ Comprehensive monitoring
- ✅ Multiple areas covered
- ✅ Enterprise-grade security

### Hardware Notes

**System Can Handle:**
- ✅ 1 camera = 15% CPU, 250MB RAM
- ✅ 2 cameras = 25% CPU, 450MB RAM
- ✅ 3 cameras = 35% CPU, 650MB RAM
- ⚠️ 4+ cameras = May slow down

---

## Step 6: Configure Settings

### Setting 1: Confidence Level

**What It Does:**
Controls how "sure" the system needs to be before flagging something as detected. Higher = fewer false alarms. Lower = catches more but some mistakes.

**How To adjust:**

1. **Find the SETTINGS section** (left panel, below cameras)
   ```
   ⚙️ SETTINGS
   Confidence: [====●========] 0.50
   ```

2. **Drag the slider left or right**

### Confidence Levels Explained

**0.1 - 0.3 (Very Sensitive)** 🔴
- Catches everything
- ⚠️ Many false alarms
- ❌ Not recommended for production
- ✅ Use only to test if cameras working

**0.4 - 0.5 (Balanced) ⭐ RECOMMENDED**
- Good balance
- Catches most real detections
- Few false alarms
- ✅ Best for most situations

**0.6 - 0.75 (Conservative)**
- Only obvious detections
- ⚠️ May miss some real events
- ✅ Use if too many false alerts from 0.50

**0.8 - 0.99 (Very Conservative)**
- Only very certain detections
- ⚠️ May miss important events
- ❌ Not recommended

**Recommended Starting Point: 0.50**

### Setting 2: Target FPS

**What It Does:**
Controls video frame rate. Higher FPS = smoother video but more CPU usage.

**How To adjust:**

1. **Find Target FPS dropdown** (below Confidence slider)
   ```
   Target FPS: [    30    ]  ▼
   ```

2. **Click dropdown to select:**
   - 10 FPS (lightest load)
   - 15 FPS
   - 20 FPS
   - 30 FPS ⭐ RECOMMENDED (smooth & balanced)
   - 60 FPS (smoothest, heavy load)

**FPS Recommendations:**

**10 FPS:**
- ✅ Lightest CPU load
- ⚠️ Video looks choppy
- ✅ Use on slow computers

**30 FPS:** ⭐ BEST
- ✅ Smooth video
- ✅ Reasonable CPU load
- ✅ Good balance for most scenarios

**60 FPS:**
- ✅ Very smooth video
- ⚠️ Double CPU usage
- ✅ Use only if needed for fast action

**Recommended Starting Point: 30 FPS**

### Settings Summary

| Setting | Recommended | Range | What It Does |
|---------|------------|-------|-------------|
| **Confidence** | 0.50 | 0.1-0.99 | Detection sensitivity |
| **FPS** | 30 | 10-60 | Video smoothness |

---

## Step 7: Start Monitoring

### Starting Monitoring

1. **With cameras selected and settings configured**

2. **Look for buttons at bottom of left panel:**
   ```
   ▶ START ALL     ⏹ STOP ALL
   ```

3. **Click: ▶ START ALL**

### What Happens Next

**Startup (3-5 seconds):**
```
Loading cameras...
Initializing detection...
```

**Success = Live Video Appears**

1. **Right panel shows live feeds:**
   ```
   🎥 LIVE FEEDS (Tab)
   
   ┌──────────────────────┐     ┌──────────────────────┐
   │  Camera 1 Video      │     │  Camera 2 Video      │
   │  [Live video stream] │     │  [Live video stream] │
   │  FPS: 29.8           │     │  FPS: 30.2           │
   └──────────────────────┘     └──────────────────────┘
   ```

2. **Statistics update:**
   ```
   📊 STATISTICS
   Total: 0 detections
   Active: 2 cameras
   Avg FPS: 30.0
   ```

3. **Detection log shows detected objects:**
   ```
   🎯 LIVE DETECTIONS (Tab)
   [14:32:47] Camera 1: Detected 1 object(s)
     • person (89% confidence)
   [14:32:49] Camera 2: Detected 2 object(s)
     • handbag (71% confidence)
     • bottle (45% confidence)
   ```

### Video Live View

**What You See on Video:**
- **Green Boxes** = High confidence (>85%) ✅
  - Trust these - object is likely correct
  - Example: A person = person
  
- **Orange Boxes** = Medium confidence (70-85%) ⚠️
  - Probably correct
  - Example: Backpack = bag shape
  
- **Red Boxes** = Lower confidence (<70%) ❌
  - May be false positive
  - Example: Shadow = person

### Stopping Monitoring

**To Stop:**
1. Click: **⏹ STOP ALL** button
2. Video feeds stop
3. Can change cameras and restart

---

## Step 8: Fine-Tune Performance

### Check Performance

**During Live Monitoring:**

1. **Look at Statistics Panel:**
   ```
   📊 STATISTICS
   Average FPS: 29.5
   Total Detections: 142
   Active Cameras: 2
   ```

2. **Monitor Per-Camera FPS:**
   ```
   Camera 1: FPS 29.8
   Camera 2: FPS 28.2
   ```

### Performance Targets

| Metric | Good | Acceptable | Poor |
|--------|------|-----------|------|
| **FPS** | 28-30 | 20-27 | <20 |
| **CPU** | <30% | 30-50% | >50% |
| **RAM** | <600MB | 600-800MB | >800MB |

### If Performance Is Bad

**Slow FPS (<20)?**
1. Lower Target FPS (30 → 20)
2. Reduce number of cameras
3. Restart application
4. Close other applications

**Too Many False Detections (Red/Orange boxes)?**
1. Raise Confidence (0.50 → 0.60)
2. Improve lighting in monitored area
3. Adjust camera angle

**Too Few Detections (Missing objects)?**
1. Lower Confidence (0.50 → 0.40)
2. Verify camera is positioned correctly
3. Check lighting

### Optimization Tweaks

**For Better Detection:**
```
Before:           After:
Confidence: 0.50  Confidence: 0.45
FPS: 30           FPS: 30
Result: More      Result: More detections
detections        Better coverage
```

**For Better Performance:**
```
Before:           After:
Cameras: 3        Cameras: 2
FPS: 30           FPS: 30
Result: Some lag  Result: Smooth
CPU: 40%          CPU: 25%
```

**For Balanced Setup:**
```
Configuration:
Cameras: 2
Confidence: 0.50
FPS: 30
Result: Good detection + Good performance
```

---

## Troubleshooting

### Problem 1: Application Won't Start

**Error: "Module not found" or "Can't find python"**

**Solution:**
1. Verify Python installed:
   - Open PowerShell
   - Type: `python --version`
   - Should show version (e.g., "Python 3.11.4")

2. If no Python:
   - Download from python.org
   - Install with "Add Python to PATH" checked
   - Restart computer
   - Try again

**Error: "Tkinter not found"**

**Solution:**
1. Tkinter often needs separate installation
2. Open PowerShell in THE EYE folder
3. Run:
   ```
   .\.venv\Scripts\python.exe -m pip install --upgrade pillow
   ```
4. Try starting again

### Problem 2: Cameras Not Detected

**No cameras appear in checkbox list**

**Check 1: Cameras plugged in?**
- Verify USB cables connected
- Try different USB port
- Try different USB cable

**Check 2: Windows sees cameras?**
1. Right-click Start → Device Manager
2. Expand "Cameras" or "Imaging devices"
3. Look for your camera(s)

**Check 3: Camera conflict?**
- Unplug camera, wait 5 seconds
- Plug back in, wait 5 seconds
- Open THE EYE again

**Solution Sequence:**
1. Unplug ALL cameras
2. Close THE EYE application
3. Wait 10 seconds
4. Plug in ONE camera only
5. Wait 5 seconds
6. Open THE EYE again
7. Does it show 1 camera? → Camera working ✅
8. Plug in 2nd camera, wait 5 seconds
9. Close/reopen THE EYE
10. Does it show 2 cameras? → Success ✅

### Problem 3: Video Feed Frozen/Choppy

**Video not updating or moving very slowly**

**Check 1: FPS too high?**
- Lower from 30 FPS to 20 FPS
- Click START again
- Better? → That was it ✅

**Check 2: Too many cameras?**
- Try with just 1 camera (uncheck others)
- Click START again
- Better? → Reduce total cameras ✅

**Check 3: CPU overloaded?**
- Close other applications (web browser, etc.)
- Only keep THE EYE open
- Click START again
- Better? → Stop using other apps ✅

**Check 4: Camera hardware issue?**
- Unplug/replug camera
- Try different camera if available

### Problem 4: No Detections (No boxes showing)

**Video shows but no detection boxes appearing**

**Check 1: Confidence too high?**
- Lower from 0.50 to 0.40
- Step forward in frame
- Any boxes? → Lower confidence ✅

**Check 2: Lighting too dark?**
- Is monitored area well-lit?
- Try in brighter location
- Any boxes? → Improve lighting ✅

**Check 3: Wrong objects?**
- THE EYE detects: people, bags, backpacks, suitcases, bottles, cups, boxes
- Try holding these items in front of camera
- Any boxes? → System working ✅

**Check 4: Camera broken?**
- Try camera in different app (Windows Camera app)
- Does it show video? → Camera works but system issue
- Doesn't show video? → Camera broken ❌

### Problem 5: Too Many False Detections

**Red boxes everywhere, seems like wrong detections**

**Check 1: Confidence too low?**
- Raise from 0.50 to 0.60
- Result: Fewer boxes → That was it ✅

**Check 2: Poor lighting?**
- Shadows create false positives
- Improve/adjust lighting
- Fewer boxes? → Lighting was issue ✅

**Check 3: Moving objects?**
- Curtains, plants, shadows can trigger detections at low confidence
- Adjust camera position
- Clean camera lens

### Problem 6: Application Runs But Shows Blank Window

**THE EYE starts but no video or controls visible**

**Wait a moment:**
- First launch loads YOLO model (3-10 seconds)
- Progress appears at bottom
- Be patient - it's loading

**If still blank after 30 seconds:**
1. Close window (X button)
2. Open PowerShell in THE EYE folder
3. Run:
   ```
   .\.venv\Scripts\python.exe TheEye_Professional.py
   ```
4. Look for error messages
5. Reference error message in [Troubleshooting](#troubleshooting)

### Problem 7: "Permission Denied" Errors

**Can't access camera or write logs**

**Solution:**
1. Close THE EYE
2. Right-click `run_professional.bat`
3. Select "Run as administrator"
4. Allow application to make changes
5. Try again

### Problem 8: System Very Slow After Starting

**Computer lags, runs slowly, fans loud**

**Check 1: Other apps running?**
- Close web browser, email, other apps
- Free up RAM/CPU
- Try again

**Check 2: Too many cameras?**
- Stop monitoring
- Uncheck some cameras
- Start only 1 camera
- If better → Don't use all cameras

**Check 3: CPU at max?**
- Lower FPS to 20 (was 30)
- Try again
- If better → Use lower FPS

**If Still Slow:**
- Your computer may not have enough power
- Options:
  - Use fewer cameras (max 1-2)
  - Lower FPS to 15-20
  - Close other applications
  - Upgrade computer hardware

### Quick Reference: Common Fixes

| Issue | Quick Fix |
|-------|-----------|
| **Won't start** | Restart computer |
| **No cameras** | Replug cameras, wait 5s |
| **Choppy video** | Lower FPS to 20 |
| **No detections** | Lower confidence to 0.40 |
| **Too many false detections** | Raise confidence to 0.60 |
| **Application slow** | Close other apps |

---

## Common Questions

### Q: Can I use phone cameras?
**A:** Yes, with a USB adapter app. Search "USB camera" on app store, install on phone, plug in USB cable.

### Q: How many cameras maximum?
**A:** Technical limit: 10+. Practical limit: 2-3 cameras for good performance on most computers.

### Q: Can I leave it running 24/7?
**A:** Yes, but not recommended without:
- Good cooling (computer ventilation)
- Reliable power (UPS backup recommended)
- Regular monitoring of logs
- Occasional restarts (weekly)

### Q: Will it detect all objects?
**A:** It specifically detects (for theft detection):
- ✅ People
- ✅ Bags, backpacks, suitcases
- ✅ Bottles, cups, boxes
- ❌ Does NOT detect: cars, animals, plants, etc.

### Q: Can I record video?
**A:** Not in current version. Detection events are logged with timestamps. Video recording planned for future update.

### Q: What about night vision/infrared?
**A:** Night vision cameras work IF:
- Camera has built-in IR lights
- Plugged in, turned on
- Connected via USB

**Regular webcams won't work in dark:**
- Need good lighting
- Infrared camera required for darkness

### Q: Can I use this remotely (from other PC)?
**A:** Not in current version. Must run on local computer with cameras attached. Remote monitoring planned for future.

### Q: How long does it last before needing restart?
**A:** Should run indefinitely, but best practice:
- Restart weekly for stability
- Monitor RAM usage (shouldn't exceed 800MB)
- If laggy after hours = restart needed

---

## Next Steps

### Day 1 - Initial Setup ✅
- [x] Check system requirements
- [x] Connect cameras
- [x] Launch THE EYE
- [x] Configure basic settings
- [x] Test with live video
- [x] Watch detection log fill up

### Day 2-7 - Optimization
- [ ] Fine-tune confidence for your environment
- [ ] Find optimal camera positions
- [ ] Adjust FPS for your hardware
- [ ] Review detection logs
- [ ] Make positioning/lighting adjustments

### Ongoing - Operations
- [ ] Check detection log daily/weekly
- [ ] Restart application weekly
- [ ] Monitor performance metrics
- [ ] Document suspicious events
- [ ] Update documentation

---

## Getting Help

### Before Contacting Support

1. **Have you tried?**
   - Restarting THE EYE
   - Restarting computer
   - Checking troubleshooting section above
   - Checking camera cables/ports

2. **Gather information:**
   - Exact error message (take screenshot)
   - What cameras you're using
   - When it started happening
   - What you did before issue started

3. **Check documentation:**
   - QUICK_REFERENCE.md - Quick tips
   - PROFESSIONAL_GUIDE.md - Detailed guide
   - SYSTEM_COMPLETE_GUIDE.md - Complete manual

### Support Information

If you need help:
- Check sections above thoroughly
- Try troubleshooting suggestions
- Document exact issue
- Take screenshots of errors

---

## Success Checklist

### You're Successfully Set Up When:

- [x] Application launches without errors
- [x] Cameras listed in checkbox area
- [x] Video feeds show live video
- [x] Detection boxes appear (green/orange/red)
- [x] Statistics show detecting objects
- [x] Detection log updates with timestamped entries
- [x] Performance is smooth (>20 FPS)
- [x] No error messages in console

### All checked? → **You're ready to deploy!** 🎉

---

## Conclusion

**Congratulations!** You now have:

✅ **Professional Surveillance** - Enterprise-grade monitoring  
✅ **Multi-Camera Support** - Simultaneous monitoring  
✅ **Real Detection** - Actual object identification  
✅ **Beautiful UI** - Professional dark interface  
✅ **Working System** - Ready for immediate use  

### Time to Deploy!

Start your monitoring now by:
1. Double-clicking `run_professional.bat`
2. Clicking your cameras
3. Clicking `▶ START ALL`

**THE EYE is now protecting your space!** 👁️

---

## Document Information

- **Version:** 1.0
- **Last Updated:** February 15, 2026
- **Setup Time:** 5-10 minutes
- **Difficulty:** Beginner-friendly
- **Platform:** Windows 10/11

For additional help, see:
- QUICK_REFERENCE.md
- PROFESSIONAL_GUIDE.md
- SYSTEM_COMPLETE_GUIDE.md

