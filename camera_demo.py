#!/usr/bin/env python3
"""
The Eye - Camera Utilities Demo
Quick examples of how to use the camera utilities
"""

from camera_utils import (
    CameraManager, 
    CameraCapture,
    MultiCameraManager,
    get_camera_options,
    format_camera_info
)
import cv2
import time


def demo_detect_cameras():
    """Demo 1: Detect all available cameras"""
    print("=" * 60)
    print("DEMO 1: Detecting Available Cameras")
    print("=" * 60)
    print()
    
    cameras = CameraManager.detect_available_cameras()
    
    if not cameras:
        print("❌ No cameras found!")
        return
    
    print(f"✅ Found {len(cameras)} camera(s)\n")
    
    for cam in cameras:
        print(f"Camera {cam['id']}: {cam['name']}")
        print(f"  Resolution: {cam['width']}x{cam['height']}")
        print(f"  FPS: {cam['fps']}")
        print(f"  Type: {cam['type']}")
        print()


def demo_test_camera():
    """Demo 2: Test camera connection"""
    print("=" * 60)
    print("DEMO 2: Testing Camera Connection")
    print("=" * 60)
    print()
    
    camera_id = 0
    print(f"Testing camera {camera_id}...")
    print()
    
    success, message = CameraManager.test_camera(camera_id)
    
    if success:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
    print()


def demo_single_capture():
    """Demo 3: Single frame capture"""
    print("=" * 60)
    print("DEMO 3: Single Frame Capture")
    print("=" * 60)
    print()
    
    print("Initializing camera...")
    cap = CameraManager.initialize_camera(0, 640, 480, 30)
    
    if cap is None:
        print("❌ Failed to initialize camera")
        return
    
    print("✅ Camera initialized")
    print()
    
    # Try to get a frame
    ret, frame = cap.read()
    
    if ret and frame is not None:
        print(f"✅ Successfully captured frame")
        print(f"  Frame shape: {frame.shape}")
        print(f"  Frame size: {frame.size} bytes")
        
        # Save demo frame
        cv2.imwrite('demo_frame.jpg', frame)
        print(f"  Saved to: demo_frame.jpg")
    else:
        print("❌ Failed to capture frame")
    
    cap.release()
    print()


def demo_continuous_capture():
    """Demo 4: Continuous capture with threading"""
    print("=" * 60)
    print("DEMO 4: Continuous Capture (5 seconds)")
    print("=" * 60)
    print()
    
    print("Starting continuous capture...")
    capture = CameraCapture(camera_id=0, width=640, height=480)
    
    if not capture.start():
        print("❌ Failed to start capture")
        return
    
    print("✅ Capture started")
    print()
    
    # Run for 5 seconds
    start_time = time.time()
    frame_count = 0
    
    while time.time() - start_time < 5:
        frame = capture.get_frame()
        
        if frame is not None:
            frame_count += 1
            fps = capture.get_fps()
            print(f"Frame {frame_count}: {frame.shape} | FPS: {fps:.1f}", end='\r')
        
        time.sleep(0.01)
    
    print()
    print()
    print(f"✅ Captured {frame_count} frames in 5 seconds")
    print(f"   Average FPS: {frame_count / 5:.1f}")
    
    capture.stop()
    print("✅ Capture stopped")
    print()


def demo_multi_camera():
    """Demo 5: Multiple camera management"""
    print("=" * 60)
    print("DEMO 5: Multi-Camera Management")
    print("=" * 60)
    print()
    
    manager = MultiCameraManager()
    
    # Try to add multiple cameras
    cameras = CameraManager.detect_available_cameras()
    
    if not cameras:
        print("❌ No cameras available for demo")
        return
    
    # Add first camera
    print(f"Adding camera {cameras[0]['id']}...")
    if manager.add_camera(cameras[0]['id'], "Front Camera"):
        print(f"✅ Added camera {cameras[0]['id']}")
    else:
        print(f"❌ Failed to add camera {cameras[0]['id']}")
    
    print()
    
    # Get frames for 3 seconds
    print("Capturing frames for 3 seconds...")
    start_time = time.time()
    frame_count = 0
    
    while time.time() - start_time < 3:
        frames = manager.get_all_frames()
        frame_count += len(frames)
        print(f"Got frames from {len(frames)} camera(s)", end='\r')
        time.sleep(0.05)
    
    print()
    print()
    print(f"✅ Captured {frame_count} frames total")
    
    # Show camera list
    print("\nManaged cameras:")
    for cam in manager.get_camera_list():
        print(f"  {cam['name']}: {cam['width']}x{cam['height']} @ {cam['fps']:.1f} fps")
    
    manager.stop_all()
    print("\n✅ All cameras stopped")
    print()


def demo_context_manager():
    """Demo 6: Using camera with context manager"""
    print("=" * 60)
    print("DEMO 6: Context Manager Usage")
    print("=" * 60)
    print()
    
    print("Using 'with' statement for automatic cleanup...")
    print()
    
    try:
        with CameraCapture(camera_id=0, width=640, height=480) as capture:
            print("✅ Camera started automatically")
            
            # Get a few frames
            for i in range(5):
                frame = capture.get_frame()
                if frame is not None:
                    print(f"  Frame {i+1}: OK")
                time.sleep(0.1)
            
            print()
            print("✅ Camera will be cleaned up automatically")
    
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()


def main():
    """Run all demos"""
    print()
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 14 + "The Eye - Camera Utilities Demo" + " " * 14 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    demos = [
        ("Detect Cameras", demo_detect_cameras),
        ("Test Camera", demo_test_camera),
        ("Single Capture", demo_single_capture),
        ("Continuous Capture", demo_continuous_capture),
        ("Multi-Camera", demo_multi_camera),
        ("Context Manager", demo_context_manager),
    ]
    
    while True:
        print("Available Demos:")
        print()
        
        for i, (name, _) in enumerate(demos, 1):
            print(f"  {i}. {name}")
        
        print(f"  {len(demos) + 1}. Run All Demos")
        print(f"  0. Exit")
        print()
        
        try:
            choice = input("Select demo (0-7): ").strip()
            choice = int(choice)
            
            if choice == 0:
                print("\nGoodbye! 👋")
                break
            
            elif choice == len(demos) + 1:
                # Run all demos
                for name, demo_func in demos:
                    try:
                        demo_func()
                        input("Press Enter to continue...")
                        print("\n" * 2)
                    except Exception as e:
                        print(f"❌ Error in {name}: {e}\n")
            
            elif 1 <= choice <= len(demos):
                name, demo_func = demos[choice - 1]
                try:
                    demo_func()
                except Exception as e:
                    print(f"❌ Error: {e}\n")
                
                input("Press Enter to continue...")
                print("\n" * 2)
            
            else:
                print("❌ Invalid choice. Try again.\n")
        
        except ValueError:
            print("❌ Invalid input. Try again.\n")
        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Goodbye! 👋")
            break


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
