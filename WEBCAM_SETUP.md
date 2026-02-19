# The Eye - Webcam Setup Guide

## 🎥 Webcam Integration

The Eye system now has comprehensive webcam support with automatic detection and management.

---

## Features

✅ **Automatic Camera Detection**
- Detects all connected cameras (webcams, USB cameras, etc.)
- Displays camera properties (resolution, FPS)
- Real-time camera health checks

✅ **Multiple Camera Support**
- Single camera mode for focused monitoring
- Multi-camera mode for monitoring multiple locations simultaneously
- Easy camera switching in the UI

✅ **Robust Capture**
- Threaded camera capture for smooth performance
- Automatic frame buffering
- Real-time FPS monitoring
- Error recovery and automatic reconnection

✅ **Camera Management**
- Add/remove cameras on the fly
- Configure camera settings (resolution, FPS)
- Test camera connections before monitoring

---

## Supported Cameras

### Webcams
- Built-in laptop/desktop webcams
- USB webcams (most standard cameras work)
- High-resolution webcams

### Network Cameras (RTSP)
- IP cameras
- CCTV systems with RTSP support
- Network video recorders (NVRs)

### Other Devices
- Smartphone cameras (via USB tethering)
- External capture cards
- Video devices on Linux/Mac

---

## Getting Started

### 1️⃣ Connect Your Camera

**USB Webcams:**
- Simply plug in the USB cable
- Windows will automatically recognize it

**Network Cameras:**
- Connect to the same network
- Note the RTSP URL (usually found in camera settings)
- Example: `rtsp://192.168.1.100:554/stream`

**Multiple Cameras:**
- Connect all devices before starting the app
- The Eye will detect them automatically

### 2️⃣ Start the Application

1. Double-click **"The Eye"** desktop icon
2. Wait for the dashboard to load
3. Complete the setup wizard if first-time setup

### 3️⃣ Camera Detection & Setup

**In the Setup Wizard:**
- Go to "System Verification" tab
- The Eye will automatically detect all connected cameras
- See detailed information for each camera:
  - Camera ID
  - Resolution
  - Frame rate
  

**Choose Detection Mode:**
- **Single Camera:** Monitor one camera feed
- **Multiple Cameras:** Monitor multiple cameras simultaneously

### 4️⃣ Start Monitoring

1. Click **"Start Monitoring"**
2. Select which camera to monitor (if you have multiple)
3. Adjust detection sensitivity
4. The live feed and detection will begin

---

## Camera Selection

### Built-in Detection

When you start the app, The Eye automatically:
- Scans for connected cameras
- Tests each camera connection
- Displays available options

### Manual Camera Selection

**In the Dashboard:**
1. Look for **"Camera Settings"** section
2. Select camera from dropdown
3. View camera properties
4. Click **"Test Camera"** to verify

**For Network Cameras:**
1. Select **"IP Camera (RTSP)"**
2. Enter the camera's RTSP URL
3. Click **"Connect"**

---

## Troubleshooting

### Camera Not Detected

**Check These:**
1. ✅ Camera is properly connected with USB
2. ✅ Camera has power (if external)
3. ✅ Camera drivers are installed
4. ✅ Other apps aren't using the camera

**Try This:**
```bash
# Run the verification script
verify_startup.bat
```

It will show all detected cameras.

### Camera Detected But Not Working

**Solutions:**
1. **Update Camera Drivers**
   - Go to Device Manager
   - Right-click camera → "Update driver"
   - Search for updates automatically

2. **Disable Other Apps**
   - Close Zoom, Skype, Teams, etc.
   - These lock camera access

3. **Restart Camera Connection**
   - Unplug USB for 5 seconds
   - Plug back in
   - Restart The Eye

4. **Check Camera Port**
   - Try different USB ports
   - USB 3.0 ports are preferred

### Multiple Cameras Not Working

**For best performance:**
- Connect max 2-3 USB cameras to same computer
- Use powered USB hub if needed
- Space cameras on different USB controllers if possible

**Network Cameras:**
- Ensure stable network connection
- Test RTSP URL in VLC: `Ctrl+N` → paste URL
- Check camera is on the same network

### Low FPS / Slow Performance

**Optimization Tips:**
1. Reduce resolution if possible (640x480 is good)
2. Lower detection sensitivity
3. Disable background apps
4. Use Single Camera mode instead of Multi-Camera
5. Update video drivers

---

## Advanced Camera Configuration

### Using Environment Variables

Create a `.env` file in the app directory:

```bash
CAMERA_0_WIDTH=1280
CAMERA_0_HEIGHT=720
CAMERA_0_FPS=30
```

### Network Camera Setup

**Example RTSP URLs:**

```
# Dahua Cameras
rtsp://admin:12345@192.168.1.100/live1

# Hikvision Cameras  
rtsp://admin:12345@192.168.1.101:554/Streaming/Channels/101

# Generic IP Camera
rtsp://192.168.1.102:554/stream

# Local Stream
rtsp://127.0.0.1:8554/live
```

---

## Performance Tips

### For Laptop/Notebook Cameras
- Use the default settings (640x480 @ 30 fps)
- Good battery life and performance balance

### For USB Webcams
- Can go up to 1920x1080 @ 30 fps
- Adjust based on system performance

### For Network Cameras
- Start at 1280x720 @ 15 fps
- Adjust for network bandwidth

### For Multi-Camera Setup
- Lower resolution for each camera
- Total FPS should not exceed 60-90 fps
- Use detection cooldown to reduce false alarms

---

## Camera & Privacy

### Important Notes

🔒 **Local Processing**
- All video processing happens locally
- No video is uploaded anywhere
- Only alerts are sent (if WhatsApp enabled)

📹 **Recording**
- Video is captured for 10 seconds on detection
- Only saved for alert evidence
- Automatically deleted after sending alert

👥 **Multi-Camera**
- Each camera monitored independently
- Separate alert history for each
- Can monitor and stop monitoring individually

---

## Command Line Camera Detection

Get camera information from terminal:

```bash
# List available cameras
python verify_startup.py

# Test specific camera
python -c "from camera_utils import CameraManager; CameraManager.test_camera(0)"

# Get camera info
python -c "from camera_utils import CameraManager; cameras = CameraManager.detect_available_cameras(); print(cameras)"
```

---

## Common Camera Specs

| Camera Type | Resolution | FPS | Cost |
|-------------|-----------|-----|------|
| Built-in Web Camera | 640x480-1280x720 | 30 | $0 |
| Basic USB Webcam | 1280x720 | 30 | $20-30 |
| Full HD Webcam | 1920x1080 | 30 | $40-60 |
| HD IP Camera | 1280x720 | 15-30 | $50-150 |
| Full HD IP Camera | 1920x1080 | 15-30 | $100-200 |

---

## Next Steps

After setup:

1. ✅ Run test detection
2. ✅ Verify alerts work
3. ✅ Optimize sensitivity settings
4. ✅ Set up WhatsApp alerts (optional)
5. ✅ Begin monitoring

---

For issues or questions, run:
```bash
verify_startup.bat
```

This will diagnose camera problems and suggest fixes.
