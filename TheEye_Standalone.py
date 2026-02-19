"""
The Eye - Standalone Desktop Application
Real-Time Theft Detection System (No Streamlit - Native Tkinter GUI)
Runs directly as a Windows desktop application with proper frame rate control
Built-in GUI framework - No external dependencies required beyond cv2, PIL, ultralytics!
"""

import sys
import cv2
import numpy as np
import threading
import time
from datetime import datetime
from collections import deque
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from PIL import Image, ImageTk
import queue

from detection import TheftDetector
from camera_utils import CameraManager


class CameraThread(threading.Thread):
    """Thread for continuous camera capture and detection"""
    
    def __init__(self, camera_id=0, width=640, height=480, target_fps=30, frame_queue=None):
        super().__init__(daemon=True)
        self.camera_id = camera_id
        self.width = width
        self.height = height
        self.target_fps = target_fps
        self.frame_queue = frame_queue or queue.Queue(maxsize=2)
        self.detection_queue = queue.Queue()
        self.running = True
        self.detector = None
        self.confidence_threshold = 0.5
        
        # FPS calculation
        self.frame_count = 0
        self.last_time = time.time()
        self.actual_fps = 0
    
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
                self.detection_queue.put({"error": f"Failed to open camera {self.camera_id}"})
                return
            
            # Initialize detector
            self.detector = TheftDetector()
            
            frame_time = 1.0 / self.target_fps  # Time between frames
            
            while self.running:
                start_time = time.time()
                
                ret, frame = cap.read()
                
                if not ret or frame is None:
                    self.detection_queue.put({"error": "Failed to read frame from camera"})
                    break
                
                # Resize if needed
                if frame.shape[1] != self.width or frame.shape[0] != self.height:
                    frame = cv2.resize(frame, (self.width, self.height))
                
                # Run detection
                detections = self.detector.detect(frame, self.confidence_threshold)
                
                # Draw detections on frame
                frame_with_detections = self._draw_detections(frame, detections)
                
                # Send frame to display queue (drop if full to maintain FPS)
                try:
                    self.frame_queue.put_nowait(frame_with_detections)
                except queue.Full:
                    pass
                
                # Send detections
                self.detection_queue.put({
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
                
                # Frame rate control (maintain consistent FPS)
                elapsed_time = time.time() - start_time
                sleep_time = frame_time - elapsed_time
                if sleep_time > 0:
                    time.sleep(sleep_time)
        
        except Exception as e:
            self.detection_queue.put({"error": f"Camera error: {str(e)}"})
        
        finally:
            if 'cap' in locals() and cap is not None:
                cap.release()
    
    def _draw_detections(self, frame, detections):
        """Draw bounding boxes and labels on frame"""
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            confidence = det['confidence']
            class_name = det['class']
            
            # Color based on confidence
            if confidence > 0.8:
                color = (0, 255, 0)  # Green - high confidence
            elif confidence > 0.6:
                color = (0, 165, 255)  # Orange - medium confidence
            else:
                color = (0, 0, 255)  # Red - low confidence
            
            # Draw bounding box
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
            
            # Draw label
            label = f"{class_name}: {confidence:.2f}"
            cv2.putText(frame, label, (int(x1), int(y1) - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame
    
    def set_confidence(self, confidence):
        """Update confidence threshold"""
        self.confidence_threshold = confidence
    
    def stop(self):
        """Stop the camera thread"""
        self.running = False


class TheEyeApp:
    """Main application class - Tkinter-based GUI"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("The Eye - Real-Time Theft Detection System")
        self.root.geometry("1400x900")
        
        self.camera_thread = None
        self.is_running = False
        self.detection_log = []
        self.detection_count = 0
        self.camera_ids = []
        
        self.frame_queue = queue.Queue(maxsize=2)
        
        self.setup_ui()
        self.detect_cameras()
        self.start_polling()
    
    def setup_ui(self):
        """Setup the user interface"""
        
        # Main container with padding
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel - Camera and controls
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Video label
        ttk.Label(left_frame, text="🎥 Live Camera Feed", font=("Arial", 12, "bold")).pack(anchor="w")
        
        self.video_label = ttk.Label(left_frame, background="#000000", relief=tk.SUNKEN)
        self.video_label.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Control frame
        control_frame = ttk.LabelFrame(left_frame, text="⚙️ Controls", padding=10)
        control_frame.pack(fill=tk.X, pady=5)
        
        # Camera selection
        ttk.Label(control_frame, text="Select Camera:").grid(row=0, column=0, sticky="w")
        self.camera_var = tk.StringVar()
        self.camera_combo = ttk.Combobox(control_frame, textvariable=self.camera_var, state="readonly", width=40)
        self.camera_combo.grid(row=0, column=1, sticky="ew", padx=5)
        control_frame.columnconfigure(1, weight=1)
        
        # Resolution settings
        ttk.Label(control_frame, text="Resolution:").grid(row=1, column=0, sticky="w", pady=5)
        res_frame = ttk.Frame(control_frame)
        res_frame.grid(row=1, column=1, sticky="ew", padx=5)
        
        self.width_var = tk.IntVar(value=640)
        ttk.Spinbox(res_frame, from_=320, to=1920, textvariable=self.width_var, width=6).pack(side=tk.LEFT)
        ttk.Label(res_frame, text="x").pack(side=tk.LEFT, padx=5)
        self.height_var = tk.IntVar(value=480)
        ttk.Spinbox(res_frame, from_=240, to=1080, textvariable=self.height_var, width=6).pack(side=tk.LEFT)
        
        # FPS settings
        ttk.Label(control_frame, text="Target FPS:").grid(row=2, column=0, sticky="w", pady=5)
        fps_frame = ttk.Frame(control_frame)
        fps_frame.grid(row=2, column=1, sticky="ew", padx=5)
        
        self.fps_var = tk.IntVar(value=30)
        ttk.Spinbox(fps_frame, from_=10, to=60, textvariable=self.fps_var, width=6).pack(side=tk.LEFT)
        ttk.Label(fps_frame, text="Actual FPS:").pack(side=tk.LEFT, padx=20)
        self.actual_fps_label = ttk.Label(fps_frame, text="0.0", foreground="green", font=("Arial", 10, "bold"))
        self.actual_fps_label.pack(side=tk.LEFT)
        
        # Confidence threshold
        ttk.Label(control_frame, text="Detection Confidence:").grid(row=3, column=0, sticky="w", pady=5)
        conf_frame = ttk.Frame(control_frame)
        conf_frame.grid(row=3, column=1, sticky="ew", padx=5)
        
        self.confidence_var = tk.DoubleVar(value=0.5)
        conf_spinbox = ttk.Spinbox(conf_frame, from_=0.1, to=0.99, increment=0.05, textvariable=self.confidence_var, width=6)
        conf_spinbox.pack(side=tk.LEFT)
        self.confidence_var.trace("w", lambda *args: self.on_confidence_changed())
        
        # Control buttons
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=10)
        
        self.start_btn = ttk.Button(button_frame, text="▶ Start Detection", command=self.start_detection)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(button_frame, text="⏹ Stop Detection", command=self.stop_detection, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Right panel - Detections and logs
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Tab widget
        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Detections tab
        detections_tab = ttk.Frame(self.notebook)
        self.notebook.add(detections_tab, text="🎯 Detections")
        
        ttk.Label(detections_tab, text="Detected Objects", font=("Arial", 10, "bold")).pack(anchor="w", padx=5, pady=5)
        self.detections_text = scrolledtext.ScrolledText(detections_tab, height=15, width=50, background="#1a1f2e", foreground="#ecf0f1")
        self.detections_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Log tab
        log_tab = ttk.Frame(self.notebook)
        self.notebook.add(log_tab, text="📋 Log")
        
        ttk.Label(log_tab, text="Detection Log", font=("Arial", 10, "bold")).pack(anchor="w", padx=5, pady=5)
        self.log_text = scrolledtext.ScrolledText(log_tab, height=15, width=50, background="#1a1f2e", foreground="#ecf0f1")
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        clear_btn = ttk.Button(log_tab, text="🗑 Clear Log", command=self.clear_log)
        clear_btn.pack(pady=5)
        
        # Statistics tab
        stats_tab = ttk.Frame(self.notebook)
        self.notebook.add(stats_tab, text="📊 Stats")
        
        ttk.Label(stats_tab, text="Statistics", font=("Arial", 10, "bold")).pack(anchor="w", padx=5, pady=5)
        self.stats_text = scrolledtext.ScrolledText(stats_tab, height=15, width=50, background="#1a1f2e", foreground="#ecf0f1")
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def detect_cameras(self):
        """Detect available cameras"""
        cameras = CameraManager.detect_available_cameras()
        
        if not cameras:
            messagebox.showwarning("No Cameras", "No cameras detected on your system.\nPlease connect a camera and restart.")
            self.camera_combo['values'] = ["No cameras available"]
            return
        
        camera_options = [f"{c['name']} ({c['width']}x{c['height']})" for c in cameras]
        self.camera_combo['values'] = camera_options
        self.camera_combo.current(0)
        self.camera_ids = [c['id'] for c in cameras]
        
        self.status_var.set(f"✅ Found {len(cameras)} camera(s)")
    
    def on_confidence_changed(self):
        """Handle confidence threshold change"""
        if self.camera_thread is not None:
            self.camera_thread.set_confidence(self.confidence_var.get())
    
    def start_detection(self):
        """Start camera and detection"""
        try:
            camera_idx = self.camera_combo.current()
            if camera_idx < 0:
                messagebox.showerror("Error", "No camera selected")
                return
            
            camera_id = self.camera_ids[camera_idx]
            
            # Create and start camera thread
            self.camera_thread = CameraThread(
                camera_id,
                self.width_var.get(),
                self.height_var.get(),
                self.fps_var.get(),
                frame_queue=self.frame_queue
            )
            
            self.camera_thread.start()
            
            # Update UI
            self.is_running = True
            self.detection_count = 0
            self.detection_log.clear()
            
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.camera_combo.config(state=tk.DISABLED)
            
            self.status_var.set("🔴 Detection running...")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start detection:\n{str(e)}")
    
    def stop_detection(self):
        """Stop camera and detection"""
        if self.camera_thread is not None:
            self.camera_thread.stop()
            self.camera_thread = None
        
        self.is_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.camera_combo.config(state="readonly")
        self.video_label.config(image="")
        
        self.status_var.set("⏸️  Stopped")
    
    def start_polling(self):
        """Start polling for camera frames and detections"""
        if self.is_running and self.camera_thread is not None:
            # Check for frames
            try:
                frame = self.frame_queue.get_nowait()
                self.display_frame(frame)
            except queue.Empty:
                pass
            
            # Check for detections
            try:
                detection_data = self.camera_thread.detection_queue.get_nowait()
                
                if "error" in detection_data:
                    messagebox.showerror("Error", detection_data["error"])
                    self.stop_detection()
                else:
                    detections = detection_data["detections"]
                    fps = detection_data["fps"]
                    timestamp = detection_data["timestamp"]
                    
                    self.update_detections(detections, fps, timestamp)
            except queue.Empty:
                pass
        
        # Schedule next poll (30ms = ~33 FPS max)
        self.root.after(30, self.start_polling)
    
    def display_frame(self, frame):
        """Display frame on label"""
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Resize for display to fit label
            h, w = rgb_frame.shape[:2]
            scale = min(640/w, 480/h)
            new_w, new_h = int(w*scale), int(h*scale)
            rgb_frame = cv2.resize(rgb_frame, (new_w, new_h))
            
            # Convert to PIL Image
            image = Image.fromarray(rgb_frame)
            photo = ImageTk.PhotoImage(image)
            
            self.video_label.config(image=photo)
            self.video_label.image = photo  # Keep a reference
        
        except Exception as e:
            print(f"Error displaying frame: {e}")
    
    def update_detections(self, detections, fps, timestamp):
        """Update detections display"""
        # Update FPS
        self.actual_fps_label.config(text=f"{fps:.1f}")
        
        # Update detections list
        detections_text = f"Total detections: {len(detections)}\n"
        detections_text += f"Detection time: {timestamp.strftime('%H:%M:%S')}\n\n"
        
        if detections:
            self.detection_count += len(detections)
            for i, det in enumerate(detections, 1):
                detections_text += f"{i}. {det['class']} - Confidence: {det['confidence']:.2%}\n"
            
            # Add to log
            time_str = timestamp.strftime("%H:%M:%S")
            log_entry = f"[{time_str}] Detected {len(detections)} object(s): "
            log_entry += ", ".join([f"{d['class']} ({d['confidence']:.2%})" for d in detections])
            self.detection_log.append(log_entry)
            
            # Update log display (last 50 entries)
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete(1.0, tk.END)
            self.log_text.insert(tk.END, "\n".join(self.detection_log[-50:]))
            self.log_text.config(state=tk.DISABLED)
        
        else:
            detections_text += "No objects detected"
        
        self.detections_text.config(state=tk.NORMAL)
        self.detections_text.delete(1.0, tk.END)
        self.detections_text.insert(tk.END, detections_text)
        self.detections_text.config(state=tk.DISABLED)
        
        # Update statistics
        self.update_statistics(fps)
    
    def update_statistics(self, fps):
        """Update statistics display"""
        stats = f"Detection Statistics\n"
        stats += f"{'='*35}\n\n"
        stats += f"Total detections logged: {self.detection_count}\n"
        stats += f"Log entries: {len(self.detection_log)}\n"
        stats += f"Camera resolution: {self.width_var.get()}x{self.height_var.get()}\n"
        stats += f"Target FPS: {self.fps_var.get()}\n"
        stats += f"Actual FPS: {self.actual_fps_label.cget('text')}\n"
        stats += f"Confidence threshold: {self.confidence_var.get():.2f}\n"
        
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, stats)
        self.stats_text.config(state=tk.DISABLED)
    
    def clear_log(self):
        """Clear the detection log"""
        self.detection_log.clear()
        self.detection_count = 0
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.status_var.set("📋 Log cleared")


def main():
    root = tk.Tk()
    
    # Set window icon if available
    try:
        root.iconbitmap(default='')
    except:
        pass
    
    app = TheEyeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
