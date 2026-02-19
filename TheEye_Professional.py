"""
The Eye - Professional Edition v2.0
Real-Time Multi-Camera Theft Detection System
Enterprise-Grade Standalone Desktop Application
"""

import sys
import cv2
import numpy as np
import threading
import time
from datetime import datetime
from collections import deque, defaultdict
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from PIL import Image, ImageTk, ImageDraw, ImageFont
import queue
import json
from pathlib import Path

from detection import TheftDetector
from camera_utils import CameraManager


class EnhancedCameraThread(threading.Thread):
    """Enhanced thread for continuous camera capture and detection"""
    
    def __init__(self, camera_id=0, camera_name="Camera", width=640, height=480, target_fps=30, frame_queue=None):
        super().__init__(daemon=True)
        self.camera_id = camera_id
        self.camera_name = camera_name
        self.width = width
        self.height = height
        self.target_fps = target_fps
        self.frame_queue = frame_queue or queue.Queue(maxsize=1)
        self.detection_queue = queue.Queue()
        self.running = True
        self.detector = None
        self.confidence_threshold = 0.5
        
        # Performance tracking
        self.frame_count = 0
        self.detection_count = 0
        self.last_time = time.time()
        self.actual_fps = 0
        self.detection_history = deque(maxlen=100)
        self.last_detections = []
        
        # Error tracking
        self.error_count = 0
        self.last_error = None
    
    def run(self):
        """Main camera capture loop"""
        try:
            # Initialize camera
            cap = CameraManager.initialize_camera(
                self.camera_id, 
                self.width, 
                self.height, 
                self.target_fps
            )
            
            if cap is None:
                error_msg = f"Failed to open camera {self.camera_id} ({self.camera_name})"
                self.last_error = error_msg
                self.detection_queue.put({"error": error_msg})
                return
            
            # Initialize detector on first run
            if self.detector is None:
                try:
                    self.detector = TheftDetector()
                except Exception as e:
                    self.detection_queue.put({"error": f"Failed to load detection model: {str(e)}"})
                    cap.release()
                    return
            
            frame_time = 1.0 / self.target_fps
            frame_skip_counter = 0
            
            while self.running:
                start_time = time.time()
                
                ret, frame = cap.read()
                
                if not ret or frame is None:
                    self.error_count += 1
                    if self.error_count > 30:  # Only report after multiple failures
                        self.detection_queue.put({"error": f"{self.camera_name}: Failed to read frame"})
                        break
                    continue
                
                self.error_count = 0  # Reset error counter on success
                
                # Resize if needed
                if frame.shape[1] != self.width or frame.shape[0] != self.height:
                    frame = cv2.resize(frame, (self.width, self.height))
                
                # Run detection
                try:
                    detections = self.detector.detect(frame, self.confidence_threshold)
                    self.last_detections = detections
                    self.detection_count += len(detections)
                    
                    # Track detection history
                    if detections:
                        self.detection_history.append({
                            'timestamp': datetime.now(),
                            'count': len(detections),
                            'classes': [d['class'] for d in detections]
                        })
                except Exception as e:
                    detections = []
                    self.detection_queue.put({"warning": f"{self.camera_name}: Detection error: {str(e)}"})
                
                # Draw detections on frame with enhanced visualization
                frame_with_detections = self._draw_detections_enhanced(frame, detections)
                
                # Add camera name and FPS overlay
                frame_with_detections = self._add_overlay(frame_with_detections, self.actual_fps, len(detections))
                
                # Send frame to display queue
                try:
                    self.frame_queue.put_nowait(frame_with_detections)
                except queue.Full:
                    pass
                
                # Send detections
                self.detection_queue.put({
                    "camera_id": self.camera_id,
                    "camera_name": self.camera_name,
                    "detections": detections,
                    "fps": self.actual_fps,
                    "timestamp": datetime.now()
                })
                
                # FPS calculation
                self.frame_count += 1
                elapsed = time.time() - self.last_time
                if elapsed >= 1.0:
                    self.actual_fps = self.frame_count / elapsed
                    self.frame_count = 0
                    self.last_time = time.time()
                
                # Frame rate control
                elapsed_time = time.time() - start_time
                sleep_time = frame_time - elapsed_time
                if sleep_time > 0:
                    time.sleep(sleep_time)
        
        except Exception as e:
            self.detection_queue.put({"error": f"Camera thread error: {str(e)}"})
        
        finally:
            if 'cap' in locals() and cap is not None:
                cap.release()
    
    def _add_overlay(self, frame, fps, detection_count):
        """Add camera info overlay"""
        overlay = frame.copy()
        
        # Add semi-transparent background
        cv2.rectangle(overlay, (5, 5), (400, 100), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Add text info
        cv2.putText(frame, f"Camera: {self.camera_name}", (15, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"FPS: {fps:.1f}", (15, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        cv2.putText(frame, f"Objects: {detection_count}", (15, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255) if detection_count > 0 else (0, 255, 0), 2)
        
        return frame
    
    def _draw_detections_enhanced(self, frame, detections):
        """Draw enhanced bounding boxes with better visualization"""
        for i, det in enumerate(detections):
            x1, y1, x2, y2 = det['bbox']
            confidence = det['confidence']
            class_name = det['class']
            
            # More vibrant colors based on confidence
            if confidence > 0.85:
                color = (0, 255, 0)  # Bright green
                thickness = 3
            elif confidence > 0.70:
                color = (0, 200, 255)  # Orange
                thickness = 2
            else:
                color = (0, 0, 255)  # Red
                thickness = 2
            
            x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
            
            # Draw rounded rectangle effect with double box
            cv2.rectangle(frame, (x1-2, y1-2), (x2+2, y2+2), (255, 255, 255), 1)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
            
            # Enhanced label with background
            label = f"{class_name} {confidence:.1%}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
            label_y = max(y1 - 8, label_size[1] + 3)
            
            # Label background
            cv2.rectangle(frame, (x1, label_y - label_size[1] - 5),
                         (x1 + label_size[0] + 5, label_y + 5), color, -1)
            cv2.putText(frame, label, (x1 + 3, label_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Draw detection count in corner
            if i == 0:
                count_text = f"{len(detections)} objects"
                cv2.putText(frame, count_text, (x2 - 200, y2 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        return frame
    
    def set_confidence(self, confidence):
        """Update confidence threshold"""
        self.confidence_threshold = confidence
    
    def stop(self):
        """Stop the camera thread"""
        self.running = False


class ProfessionalTheEyeApp:
    """Professional multi-camera detection application"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("THE EYE - Professional Multi-Camera Detection System v2.0")
        self.root.geometry("1600x1000")
        
        # Set dark theme
        self.setup_theme()
        
        self.camera_threads = {}
        self.is_running = False
        self.detection_log = []
        self.total_detections = 0
        self.active_cameras = []
        
        self.setup_ui()
        self.detect_available_cameras()
        self.start_polling()
    
    def setup_theme(self):
        """Setup professional dark theme"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Dark theme colors
        bg_color = '#1a1a1a'
        fg_color = '#ffffff'
        accent = '#00d4ff'
        
        style.configure('TFrame', background=bg_color, foreground=fg_color)
        style.configure('TLabel', background=bg_color, foreground=fg_color, font=('Segoe UI', 10))
        style.configure('Title.TLabel', background=bg_color, foreground=accent, font=('Segoe UI', 14, 'bold'))
        style.configure('Subtitle.TLabel', background=bg_color, foreground='#cccccc', font=('Segoe UI', 10))
        style.configure('TButton', font=('Segoe UI', 10))
        style.configure('Accent.TButton', foreground=accent)
        
        self.root.configure(bg=bg_color)
    
    def setup_ui(self):
        """Setup professional user interface"""
        
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, padx=15, pady=15)
        
        title_label = ttk.Label(header_frame, text="👁️ THE EYE - Professional Detection System", style='Title.TLabel')
        title_label.pack(anchor="w")
        
        subtitle_label = ttk.Label(header_frame, text="Real-Time Multi-Camera Surveillance & Detection", style='Subtitle.TLabel')
        subtitle_label.pack(anchor="w")
        
        # Content area
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Left panel - Camera controls
        left_panel = ttk.LabelFrame(content_frame, text="📷 Camera Management", padding=15)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))
        
        # Camera list with checkboxes
        ttk.Label(left_panel, text="Available Cameras:", style='Subtitle.TLabel').pack(anchor="w", pady=(0, 10))
        
        self.camera_vars = {}
        self.camera_checks = {}
        self.camera_listbox_frame = ttk.Frame(left_panel)
        self.camera_listbox_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Control buttons
        button_frame = ttk.Frame(left_panel)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.start_btn = ttk.Button(button_frame, text="▶ Start All", command=self.start_all_cameras)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(button_frame, text="⏹ Stop All", command=self.stop_all_cameras, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Settings
        settings_frame = ttk.LabelFrame(left_panel, text="⚙️ Settings", padding=10)
        settings_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(settings_frame, text="Confidence:").pack(anchor="w")
        self.confidence_var = tk.DoubleVar(value=0.5)
        confidence_scale = ttk.Scale(settings_frame, from_=0.1, to=0.99, variable=self.confidence_var, 
                                     orient=tk.HORIZONTAL, command=self.on_confidence_changed)
        confidence_scale.pack(fill=tk.X, pady=5)
        self.confidence_label = ttk.Label(settings_frame, text="0.50")
        self.confidence_label.pack(anchor="e")
        
        ttk.Label(settings_frame, text="Target FPS:", pady=(10, 0)).pack(anchor="w")
        self.fps_var = tk.IntVar(value=30)
        ttk.Spinbox(settings_frame, from_=10, to=60, textvariable=self.fps_var).pack(fill=tk.X)
        
        # Statistics panel
        stats_frame = ttk.LabelFrame(left_panel, text="📊 Statistics", padding=10)
        stats_frame.pack(fill=tk.X, pady=10)
        
        self.total_label = ttk.Label(stats_frame, text="Total Detections: 0", style='Subtitle.TLabel')
        self.total_label.pack(anchor="w", pady=5)
        
        self.active_label = ttk.Label(stats_frame, text="Active Cameras: 0", style='Subtitle.TLabel')
        self.active_label.pack(anchor="w", pady=5)
        
        self.fps_display_label = ttk.Label(stats_frame, text="Avg FPS: 0.0", style='Subtitle.TLabel')
        self.fps_display_label.pack(anchor="w", pady=5)
        
        # Right panel - Camera feeds and logs
        right_panel = ttk.Frame(content_frame)
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Tabbed interface
        self.notebook = ttk.Notebook(right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Cameras tab
        cameras_tab = ttk.Frame(self.notebook)
        self.notebook.add(cameras_tab, text="🎥 Live Feeds")
        
        ttk.Label(cameras_tab, text="Multi-Camera View", style='Title.TLabel').pack(anchor="w", padx=10, pady=10)
        
        # Scrollable camera feeds container
        feeds_scroll = ttk.Frame(cameras_tab)
        feeds_scroll.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.feeds_frame = ttk.Frame(feeds_scroll)
        self.feeds_frame.pack(fill=tk.BOTH, expand=True)
        
        # Detections tab
        detections_tab = ttk.Frame(self.notebook)
        self.notebook.add(detections_tab, text="🎯 Live Detections")
        
        ttk.Label(detections_tab, text="Real-Time Detection Log", style='Title.TLabel').pack(anchor="w", padx=10, pady=10)
        
        self.detections_text = scrolledtext.ScrolledText(detections_tab, height=20, background="#222222", 
                                                        foreground="#00ff00", font=("Courier", 9))
        self.detections_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Clear button
        clear_btn = ttk.Button(detections_tab, text="🗑 Clear Log", command=self.clear_log)
        clear_btn.pack(pady=10)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, font=('Segoe UI', 9))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)
    
    def detect_available_cameras(self):
        """Detect and display available cameras"""
        cameras = CameraManager.detect_available_cameras()
        
        if not cameras:
            messagebox.showwarning("No Cameras", "No cameras detected. Please connect a camera.")
            self.add_camera_checkbox("No cameras available", -1, False)
            return
        
        self.available_cameras = cameras
        
        for camera in cameras:
            camera_id = camera['id']
            camera_name = f"{camera['name']} ({camera['width']}x{camera['height']})"
            self.add_camera_checkbox(camera_name, camera_id, True)
        
        self.status_var.set(f"✅ Found {len(cameras)} camera(s)")
    
    def add_camera_checkbox(self, label, camera_id, enabled):
        """Add camera to selection list"""
        var = tk.BooleanVar(value=False)
        self.camera_vars[camera_id] = var
        
        check = ttk.Checkbutton(self.camera_listbox_frame, text=label, variable=var, state=tk.NORMAL if enabled else tk.DISABLED)
        check.pack(anchor="w", pady=5)
        self.camera_checks[camera_id] = check
    
    def on_confidence_changed(self, value):
        """Update confidence threshold display and in threads"""
        conf_value = float(value)
        self.confidence_label.config(text=f"{conf_value:.2f}")
        
        for thread in self.camera_threads.values():
            thread.set_confidence(conf_value)
    
    def start_all_cameras(self):
        """Start selected cameras"""
        selected = [cid for cid, var in self.camera_vars.items() if var.get() and cid >= 0]
        
        if not selected:
            messagebox.showwarning("No Selection", "Please select at least one camera")
            return
        
        try:
            for camera_id in selected:
                if camera_id not in self.camera_threads:
                    # Find camera info
                    camera_info = next((c for c in self.available_cameras if c['id'] == camera_id), None)
                    if camera_info:
                        camera_name = camera_info['name']
                        
                        # Create thread
                        thread = EnhancedCameraThread(
                            camera_id,
                            camera_name,
                            camera_info['width'],
                            camera_info['height'],
                            self.fps_var.get(),
                            frame_queue=queue.Queue(maxsize=1)
                        )
                        
                        thread.confidence_threshold = self.confidence_var.get()
                        thread.start()
                        self.camera_threads[camera_id] = thread
                        self.active_cameras.append(camera_id)
                        
                        # Create display frame
                        self.create_camera_display(camera_id, camera_name)
            
            self.is_running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.status_var.set(f"🔴 Running {len(self.active_cameras)} camera(s)...")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start cameras:\n{str(e)}")
    
    def stop_all_cameras(self):
        """Stop all cameras"""
        for thread in self.camera_threads.values():
            thread.stop()
        
        self.camera_threads.clear()
        self.active_cameras.clear()
        
        # Clear displays
        for widget in self.feeds_frame.winfo_children():
            widget.destroy()
        
        self.is_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.active_label.config(text="Active Cameras: 0")
        self.fps_display_label.config(text="Avg FPS: 0.0")
        self.status_var.set("⏸️  Stopped")
    
    def create_camera_display(self, camera_id, camera_name):
        """Create display frame for camera"""
        camera_frame = ttk.LabelFrame(self.feeds_frame, text=f"📹 {camera_name}", padding=5)
        camera_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        video_label = ttk.Label(camera_frame, background="#000000")
        video_label.pack(fill=tk.BOTH, expand=True)
        
        # Store reference
        if not hasattr(self, 'camera_displays'):
            self.camera_displays = {}
        self.camera_displays[camera_id] = video_label
    
    def start_polling(self):
        """Poll for frames and detections"""
        if self.is_running:
            avg_fps = 0
            active_count = len([t for t in self.camera_threads.keys() if self.camera_threads[t].running])
            active_cameras_display = len(self.active_cameras)
            
            for camera_id, thread in list(self.camera_threads.items()):
                if not thread.running:
                    self.camera_threads.pop(camera_id, None)
                    continue
                
                # Check for frames
                try:
                    frame = thread.frame_queue.get_nowait()
                    self.display_camera_frame(camera_id, frame)
                except queue.Empty:
                    pass
                
                # Check for detections
                try:
                    while True:
                        detection_data = thread.detection_queue.get_nowait()
                        
                        if "error" in detection_data:
                            messagebox.showerror("Error", detection_data["error"])
                            thread.stop()
                        else:
                            self.update_detections_display(detection_data)
                except queue.Empty:
                    pass
                
                avg_fps += thread.actual_fps
            
            if active_count > 0:
                avg_fps /= active_count
            
            self.fps_display_label.config(text=f"Avg FPS: {avg_fps:.1f}")
            self.active_label.config(text=f"Active Cameras: {active_cameras_display}")
        
        self.root.after(30, self.start_polling)
    
    def display_camera_frame(self, camera_id, frame):
        """Display camera frame"""
        try:
            if not hasattr(self, 'camera_displays') or camera_id not in self.camera_displays:
                return
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w = rgb_frame.shape[:2]
            
            # Scale to fit
            max_h, max_w = 300, 400
            scale = min(max_w/w, max_h/h)
            new_w, new_h = int(w*scale), int(h*scale)
            rgb_frame = cv2.resize(rgb_frame, (new_w, new_h))
            
            image = Image.fromarray(rgb_frame)
            photo = ImageTk.PhotoImage(image)
            
            label = self.camera_displays[camera_id]
            label.config(image=photo)
            label.image = photo
        
        except Exception as e:
            print(f"Frame display error: {e}")
    
    def update_detections_display(self, detection_data):
        """Update detections display"""
        camera_name = detection_data.get("camera_name", "Unknown")
        detections = detection_data.get("detections", [])
        timestamp = detection_data.get("timestamp", datetime.now())
        
        if detections:
            self.total_detections += len(detections)
            self.total_label.config(text=f"Total Detections: {self.total_detections}")
            
            time_str = timestamp.strftime("%H:%M:%S")
            log_entry = f"[{time_str}] {camera_name}: Detected {len(detections)} object(s)\n"
            
            for det in detections:
                log_entry += f"  • {det['class']} ({det['confidence']:.1%} confidence)\n"
            
            log_entry += "\n"
            self.detection_log.append(log_entry)
            
            # Update display (last 1000 entries)
            self.detections_text.config(state=tk.NORMAL)
            self.detections_text.delete(1.0, tk.END)
            self.detections_text.insert(tk.END, "".join(self.detection_log[-50:]))
            self.detections_text.see(tk.END)
            self.detections_text.config(state=tk.DISABLED)
    
    def clear_log(self):
        """Clear detection log"""
        self.detection_log.clear()
        self.total_detections = 0
        self.total_label.config(text="Total Detections: 0")
        self.detections_text.config(state=tk.NORMAL)
        self.detections_text.delete(1.0, tk.END)
        self.detections_text.config(state=tk.DISABLED)
        self.status_var.set("Log cleared")


def main():
    root = tk.Tk()
    
    # Configure root window appearance
    try:
        root.tk.call('tk', 'scaling', 2.0)
    except:
        pass
    
    app = ProfessionalTheEyeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
