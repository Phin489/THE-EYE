"""
The Eye - Camera Utilities Module
Handles webcam/camera detection, initialization, and management
"""

import cv2
import numpy as np
from typing import List, Dict, Optional, Tuple
import threading
import time
from collections import deque


class CameraManager:
    """Manages camera detection and initialization"""
    
    @staticmethod
    def detect_available_cameras(max_cameras: int = 5) -> List[Dict]:
        """
        Detect all available cameras on the system
        
        Args:
            max_cameras: Maximum cameras to check for (0-4 typically)
            
        Returns:
            List of available cameras with their properties
        """
        available_cameras = []
        
        for camera_id in range(max_cameras):
            try:
                cap = cv2.VideoCapture(camera_id)
                
                if cap.isOpened():
                    # Get camera properties
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    fps = int(cap.get(cv2.CAP_PROP_FPS))
                    
                    # Ensure we have valid dimensions
                    if width == 0:
                        width = 640
                    if height == 0:
                        height = 480
                    if fps == 0:
                        fps = 30
                    
                    camera_info = {
                        'id': camera_id,
                        'name': f'Camera {camera_id}',
                        'width': width,
                        'height': height,
                        'fps': fps,
                        'type': 'Webcam',
                        'source': camera_id,
                    }
                    
                    available_cameras.append(camera_info)
                    cap.release()
                    
            except Exception as e:
                print(f"Error checking camera {camera_id}: {str(e)}")
                continue
        
        return available_cameras
    
    @staticmethod
    def get_camera_names() -> Dict[int, str]:
        """Get human-readable names for available cameras"""
        cameras = CameraManager.detect_available_cameras()
        return {cam['id']: cam['name'] for cam in cameras}
    
    @staticmethod
    def test_camera(camera_id: int = 0, timeout: int = 3) -> Tuple[bool, str]:
        """
        Test if a camera is working
        
        Args:
            camera_id: Camera ID to test
            timeout: How long to test (seconds)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            cap = cv2.VideoCapture(camera_id)
            
            if not cap.isOpened():
                return False, "Camera device not found"
            
            # Try to read a frame
            ret, frame = cap.read()
            
            if not ret or frame is None:
                cap.release()
                return False, "Camera found but cannot capture frames"
            
            # Check frame validity
            if frame.size == 0:
                cap.release()
                return False, "Camera returned empty frame"
            
            cap.release()
            
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            return True, f"Camera working ({width}x{height})"
            
        except Exception as e:
            return False, f"Error testing camera: {str(e)}"
    
    @staticmethod
    def initialize_camera(camera_id: int = 0, 
                         width: int = 640, 
                         height: int = 480,
                         fps: int = 30) -> Optional[cv2.VideoCapture]:
        """
        Initialize a camera with specific properties
        
        Args:
            camera_id: Which camera to initialize
            width: Desired frame width
            height: Desired frame height
            fps: Desired frames per second
            
        Returns:
            VideoCapture object or None if failed
        """
        try:
            cap = cv2.VideoCapture(camera_id)
            
            if not cap.isOpened():
                print(f"❌ Failed to open camera {camera_id}")
                return None
            
            # Set camera properties
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            cap.set(cv2.CAP_PROP_FPS, fps)
            
            # Hardware acceleration if available
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            # Verify it's working
            ret, frame = cap.read()
            if not ret or frame is None:
                cap.release()
                print(f"❌ Camera {camera_id} opened but cannot read frames")
                return None
            
            print(f"✅ Camera {camera_id} initialized successfully ({width}x{height} @ {fps} fps)")
            return cap
            
        except Exception as e:
            print(f"❌ Error initializing camera {camera_id}: {str(e)}")
            return None


class CameraCapture:
    """Continuous camera capture with threading"""
    
    def __init__(self, camera_id: int = 0, width: int = 640, height: int = 480):
        """Initialize camera capture"""
        self.camera_id = camera_id
        self.width = width
        self.height = height
        self.cap = None
        self.is_running = False
        self.frame = None
        self.frame_lock = threading.Lock()
        self.thread = None
        self.frame_count = 0
        self.fps_timer = time.time()
        self.current_fps = 0
    
    def start(self) -> bool:
        """Start camera capture"""
        if self.is_running:
            return True
        
        self.cap = CameraManager.initialize_camera(
            self.camera_id, 
            self.width, 
            self.height
        )
        
        if self.cap is None:
            return False
        
        self.is_running = True
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()
        
        return True
    
    def _capture_loop(self):
        """Main capture loop running in background thread"""
        while self.is_running:
            try:
                ret, frame = self.cap.read()
                
                if ret and frame is not None:
                    with self.frame_lock:
                        self.frame = frame
                        self.frame_count += 1
                    
                    # Calculate FPS
                    elapsed = time.time() - self.fps_timer
                    if elapsed >= 1.0:
                        self.current_fps = self.frame_count / elapsed
                        self.frame_count = 0
                        self.fps_timer = time.time()
                
            except Exception as e:
                print(f"Error in capture loop: {str(e)}")
                time.sleep(0.1)
    
    def get_frame(self) -> Optional[np.ndarray]:
        """Get the latest frame"""
        with self.frame_lock:
            if self.frame is not None:
                return self.frame.copy()
        return None
    
    def get_fps(self) -> float:
        """Get current FPS"""
        return self.current_fps
    
    def stop(self):
        """Stop camera capture"""
        if not self.is_running:
            return
        
        self.is_running = False
        
        if self.thread:
            self.thread.join(timeout=2)
        
        if self.cap:
            self.cap.release()
        
        self.cap = None
        self.frame = None
    
    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self
    
    def __exit__(self, *args):
        """Context manager exit"""
        self.stop()


class MultiCameraManager:
    """Manages multiple cameras simultaneously"""
    
    def __init__(self):
        """Initialize multi-camera manager"""
        self.cameras = {}  # {camera_id: CameraCapture}
        self.active_cameras = set()
    
    def add_camera(self, camera_id: int, name: str = "", 
                   width: int = 640, height: int = 480) -> bool:
        """Add a camera to management"""
        try:
            if camera_id in self.cameras:
                return True
            
            capture = CameraCapture(camera_id, width, height)
            
            if not capture.start():
                return False
            
            self.cameras[camera_id] = {
                'capture': capture,
                'name': name or f'Camera {camera_id}',
                'width': width,
                'height': height,
            }
            
            self.active_cameras.add(camera_id)
            return True
            
        except Exception as e:
            print(f"Error adding camera {camera_id}: {str(e)}")
            return False
    
    def remove_camera(self, camera_id: int) -> bool:
        """Remove a camera from management"""
        try:
            if camera_id not in self.cameras:
                return False
            
            camera = self.cameras[camera_id]['capture']
            camera.stop()
            
            del self.cameras[camera_id]
            self.active_cameras.discard(camera_id)
            
            return True
            
        except Exception as e:
            print(f"Error removing camera {camera_id}: {str(e)}")
            return False
    
    def get_frame(self, camera_id: int) -> Optional[np.ndarray]:
        """Get frame from specific camera"""
        if camera_id not in self.cameras:
            return None
        
        return self.cameras[camera_id]['capture'].get_frame()
    
    def get_all_frames(self) -> Dict[int, np.ndarray]:
        """Get frames from all active cameras"""
        frames = {}
        
        for camera_id in self.active_cameras:
            frame = self.get_frame(camera_id)
            if frame is not None:
                frames[camera_id] = frame
        
        return frames
    
    def stop_all(self):
        """Stop all cameras"""
        for camera_id in list(self.cameras.keys()):
            self.remove_camera(camera_id)
        
        self.cameras.clear()
        self.active_cameras.clear()
    
    def get_camera_list(self) -> List[Dict]:
        """Get list of all managed cameras"""
        return [
            {
                'id': cid,
                'name': info['name'],
                'width': info['width'],
                'height': info['height'],
                'fps': info['capture'].get_fps(),
            }
            for cid, info in self.cameras.items()
        ]


def get_camera_options() -> List[str]:
    """
    Get nicely formatted camera options for UI
    
    Returns:
        List of camera descriptions
    """
    cameras = CameraManager.detect_available_cameras()
    
    options = []
    
    for cam in cameras:
        description = f"Camera {cam['id']} - {cam['name']} ({cam['width']}x{cam['height']})"
        options.append(description)
    
    if not options:
        options = ["No cameras detected - Check system settings"]
    
    return options


def format_camera_info(camera_id: int = 0) -> str:
    """Get formatted camera information"""
    cameras = CameraManager.detect_available_cameras()
    
    for cam in cameras:
        if cam['id'] == camera_id:
            return f"📷 {cam['name']} ({cam['width']}x{cam['height']} @ {cam['fps']} fps)"
    
    return "No camera information available"
