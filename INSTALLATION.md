# 👁️ THE EYE - Quick Installation Guide

**Complete setup in 5 minutes for new users**

---

## Prerequisites

- Windows 10/11 PC
- 4GB RAM minimum
- USB cameras
- Python 3.10+ (included with system)

---

## Step 1: Verify Files Downloaded

Open folder: `C:\Users\[YourUsername]\Desktop\THE EYE`

Check these files exist:
- ✅ `run_professional.bat`
- ✅ `TheEye_Professional.py`
- ✅ `.venv` folder
- ✅ `detection.py`

All present? → Continue to Step 2

---

## Step 2: Connect Your Cameras

1. **Plug USB cameras into PC**
   - Use any available USB port
   - One camera minimum
   - Wait 3-5 seconds per camera for recognition

2. **Verify Windows sees cameras**
   - Right-click Start → Device Manager
   - Expand "Cameras"
   - Should see your camera(s) listed

---

## Step 3: Launch THE EYE

**Easiest Method:**
1. Open: `C:\Users\[YourUsername]\Desktop\THE EYE`
2. Double-click: `run_professional.bat`
3. Wait 3-10 seconds for application to start

**You should see:** Black window with controls on left, video areas on right

---

## Step 4: Select Cameras

In the application window, LEFT panel:

1. **Find CAMERA MANAGEMENT section**
2. **Check boxes next to cameras you want to monitor**
   - 1 camera: check Camera 1 only
   - 2 cameras: check Camera 1 AND Camera 2
   - 3+ cameras: check all you want

---

## Step 5: Configure Settings

**Confidence Slider** (left panel):
- Default: 0.50 ← **RECOMMENDED**
- Lower (0.40) = More detections, more false alarms
- Higher (0.60) = Fewer false alarms, may miss some

**Target FPS** (left panel):
- Default: 30 FPS ← **RECOMMENDED**
- Lower (20) = Lighter CPU load, choppier video
- Higher (60) = Smoother video, heavier load

---

## Step 6: Start Monitoring

1. **Click button: ▶ START ALL** (left panel, bottom)
2. **Wait 2-3 seconds**
3. **Live video appears** on right panel
4. **Detection boxes appear** in video (colored boxes around detected objects)

---

## Step 7: Monitor

**Right panel shows:**
- 🎥 **Live Feeds** - Real-time video feeds
- 🎯 **Live Detections** - Timestamped log of detected objects
- 📊 **Statistics** - Total detections, active cameras, FPS

**Color Legend:**
- 🟢 **Green** = High confidence (>85%) - Trust it
- 🟠 **Orange** = Medium confidence (70-85%) - Probably correct
- 🔴 **Red** = Lower confidence (<70%) - May be false alarm

---

## Troubleshooting Quick Fixes

| Problem | Fix |
|---------|-----|
| **App won't start** | Restart computer, try again |
| **No cameras showing** | Replug cameras, wait 5s, close/reopen app |
| **Choppy video** | Lower FPS to 20, close other apps |
| **No detection boxes** | Lower confidence to 0.40, check lighting |
| **Too many false alarms** | Raise confidence to 0.60 |
| **System slows down** | Close other apps, use fewer cameras |

---

## You're Set Up! 🎉

Your system is now:
- ✅ Monitoring live video feeds
- ✅ Detecting objects in real-time
- ✅ Logging detections with timestamps
- ✅ Ready for production use

### To Stop
Click: **⏹ STOP ALL** (left panel)

### To Modify
Change confidence/FPS, then click **▶ START ALL** again

---

## Next Steps

1. **Test Your Setup** - Move in front of cameras, see if detected
2. **Fine-Tune** - Adjust confidence based on results
3. **Position Cameras** - Optimize angles for coverage
4. **Leave Running** - Monitor 24/7 as needed

---

## Performance Targets

This system should run with:
- **FPS:** 25-30 minimum
- **CPU:** <40%
- **RAM:** 400-800MB
- **No lag:** Video smooth, responsive

If slower, see troubleshooting above.

---

## Additional Resources

For more detailed information, see:
- **USER_SETUP_GUIDE.md** - Complete step-by-step guide
- **QUICK_REFERENCE.md** - Quick tips and shortcuts
- **PROFESSIONAL_GUIDE.md** - Detailed configuration

---

## Support Checklist

Before contacting support, verify:
- [x] Cameras connected and recognized
- [x] Application launches without error
- [x] Live video appears on screen
- [x] Detection boxes show (try moving in front of camera)
- [x] Detection log updates

All checked? **System is working correctly.** 🚀

---

**Version:** 1.0  
**Date:** February 15, 2026  
**Setup Time:** 5 minutes  
**Difficulty:** Beginner-friendly

