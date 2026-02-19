"""
The Eye - YOLOv11 Theft Detection Module
Handles real-time object detection using Ultralytics YOLOv11
"""

import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Dict, Optional, Tuple
import os
import tempfile
from collections import deque
from datetime import datetime
import torch


class TheftDetector:
    """YOLOv11-based theft detection system"""

    def __init__(self, model_path: Optional[str] = None, device: str = 'cpu'):
        """
        Initialize the theft detector

        Args:
            model_path: Path to custom YOLOv11 model weights (.pt file)
                       If None, uses pre-trained YOLOv11 model
            device: 'cpu' or 'cuda'
        """
        self.model = None
        self.model_path = model_path
        self.device = device

        # Theft-related classes (COCO dataset classes that might indicate theft)
        self.theft_classes = {
            'person': 0,
            'handbag': 26,
            'backpack': 24,
            'suitcase': 28,
            'bottle': 39,
            'cup': 41,
            'box': 47,
        }

        # Suspicious behavior patterns
        self.suspicious_actions = [
            'concealment',  # Item hidden in pocket/bag
            'rapid_movement',  # Quick grabbing
            'loitering',  # Extended presence
        ]

        self.load_model()

    def load_model(self):
        """Load YOLOv11 model with optimizations for speed"""
        try:
            print("\n" + "="*50)
            print("🤖 YOLO DETECTION MODEL INITIALIZATION")
            print("="*50)

            if self.model_path and os.path.exists(self.model_path):
                print(f"📂 Loading model: {self.model_path}")
                self.model = YOLO(self.model_path)
            else:
                # Try to load from current directory first
                model_file = 'yolo11n.pt'
                if os.path.exists(model_file):
                    print(f"📂 Loading YOLOv11 Nano from: {model_file}")
                    self.model = YOLO(model_file)
                else:
                    print(f"⏳ YOLOv11 model not found locally")
                    print(f"📥 Downloading YOLOv11 Nano (48.8 MB)...")
                    self.model = YOLO('yolo11n.pt')

            # Move to specified device
            if self.device == 'cuda' and torch.cuda.is_available():
                self.model.to('cuda')
                print(f"✅ Model moved to GPU (CUDA)")
            else:
                self.model.to('cpu')
                print(f"✅ Model running on CPU")

            print(f"✅ Model loaded successfully!")
            print(f"📊 Model type: YOLOv11")
            print(f"⚡ Device: {self.device.upper()}")

            # Try to fuse for efficiency
            try:
                self.model.fuse()
                print(f"🔧 Model fused for efficiency")
            except:
                print(f"ℹ️  Model fusion skipped")

            print("="*50 + "\n")

        except Exception as e:
            print(f"❌ FATAL: Failed to load model: {str(e)}")
            print(f"💡 Troubleshooting:")
            print(f"   1. Check internet connection for auto-download")
            print(f"   2. Manual download: pip install ultralytics")
            print(f"   3. Ensure yolo11n.pt exists in application directory")
            raise

    def detect(self, frame: np.ndarray, confidence: float = 0.5) -> List[Dict]:
        """
        Detect objects in a frame with optimized inference settings

        Args:
            frame: Input image frame (BGR format)
            confidence: Minimum confidence threshold

        Returns:
            List of detection dictionaries with 'class', 'confidence', 'bbox'
        """
        if self.model is None:
            return []

        try:
            # Ensure frame is valid
            if frame is None or frame.size == 0:
                return []

            # Optimize inference for speed - use balanced settings
            try:
                results = self.model.predict(
                    source=frame,
                    conf=max(0.1, min(confidence, 0.95)),  # Clamp confidence
                    verbose=False,
                    imgsz=416,  # Balanced size for speed/accuracy
                    device=self.device,
                    agnostic_nms=True,
                    max_det=300,
                    line_width=2
                )
            except:
                # Fallback to simpler inference if predict fails
                results = self.model(
                    frame,
                    conf=max(0.1, min(confidence, 0.95)),
                    verbose=False
                )

            detections = []

            if results and len(results) > 0:
                result = results[0]
                boxes = result.boxes
                names = result.names

                if boxes is not None and len(boxes) > 0:
                    for idx in range(len(boxes)):
                        try:
                            box = boxes[idx]

                            # Get confidence and class
                            conf = float(box.conf[0])
                            cls_id = int(box.cls[0])
                            cls_name = names.get(cls_id, f"class_{cls_id}")

                            # Get bounding box coordinates
                            xyxy = box.xyxy[0]
                            if len(xyxy) >= 4:
                                x1, y1, x2, y2 = float(xyxy[0]), float(xyxy[1]), float(xyxy[2]), float(xyxy[3])

                                # Ensure valid coordinates
                                if x1 < x2 and y1 < y2 and x1 >= 0 and y1 >= 0:
                                    is_theft_related = self._is_theft_related(cls_name, cls_id)

                                    detections.append({
                                        'class': cls_name,
                                        'class_id': cls_id,
                                        'confidence': conf,
                                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                                        'is_theft_related': is_theft_related
                                    })
                        except Exception as e:
                            # Skip this detection on error
                            continue

            return detections

        except Exception as e:
            print(f"⚠️  Detection error (continuing): {str(e)}")
            return []  # Return empty list instead of failing

    def _is_theft_related(self, class_name: str, class_id: int) -> bool:
        """Check if detected object is theft-related"""
        # Check if it's a person (potential thief)
        if class_name == 'person':
            return True

        # Check if it's a concealable item
        concealable_items = ['handbag', 'backpack', 'suitcase', 'bottle', 'cup', 'box']
        if class_name.lower() in concealable_items:
            return True

        return False

    def detect_concealment(self, detections: List[Dict], frame: np.ndarray) -> bool:
        """
        Detect concealment behavior (item in pocket/bag)

        Args:
            detections: List of current detections
            frame: Current frame

        Returns:
            True if concealment detected
        """
        # Look for person + item interactions
        persons = [d for d in detections if d['class'] == 'person']
        items = [d for d in detections if d['is_theft_related'] and d['class'] != 'person']

        if len(persons) > 0 and len(items) > 0:
            # Check if item is near person's body region (pocket/bag area)
            for person in persons:
                px1, py1, px2, py2 = person['bbox']
                person_center_y = (py1 + py2) / 2

                for item in items:
                    ix1, iy1, ix2, iy2 = item['bbox']
                    item_center_y = (iy1 + iy2) / 2

                    # Check if item is in person's torso region (concealment zone)
                    if py1 < item_center_y < py2:
                        # Item is in person's body region - possible concealment
                        return True

        return False

    def draw_results(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw detection results on frame

        Args:
            frame: Input frame
            detections: List of detection dictionaries

        Returns:
            Annotated frame
        """
        annotated_frame = frame.copy()

        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            class_name = det['class']
            confidence = det['confidence']
            is_theft = det['is_theft_related']

            # Choose color based on threat level
            if is_theft:
                color = (0, 0, 255)  # Red for theft-related
                thickness = 3
            else:
                color = (0, 255, 0)  # Green for normal
                thickness = 2

            # Draw bounding box
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, thickness)

            # Draw label
            label = f"{class_name}: {confidence:.2f}"
            if is_theft:
                label = f"🚨 {label}"

            # Label background
            (text_width, text_height), baseline = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
            )
            cv2.rectangle(
                annotated_frame,
                (x1, y1 - text_height - 10),
                (x1 + text_width, y1),
                color,
                -1
            )

            # Label text
            cv2.putText(
                annotated_frame,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

        return annotated_frame

    def get_detection_summary(self, detections: List[Dict]) -> Dict:
        """Get summary statistics of detections"""
        if not detections:
            return {
                'total': 0,
                'theft_related': 0,
                'persons': 0,
                'items': 0
            }

        theft_count = sum(1 for d in detections if d['is_theft_related'])
        person_count = sum(1 for d in detections if d['class'] == 'person')
        item_count = sum(1 for d in detections if d['is_theft_related'] and d['class'] != 'person')

        return {
            'total': len(detections),
            'theft_related': theft_count,
            'persons': person_count,
            'items': item_count
        }


class VideoBuffer:
    """Stores the last 10 seconds of video frames for evidence capture"""

    def __init__(self, fps: int = 30, duration_secs: int = 10):
        """
        Initialize video buffer

        Args:
            fps: Frames per second (default 30)
            duration_secs: Duration to keep in buffer (default 10 seconds)
        """
        self.fps = fps
        self.duration_secs = duration_secs
        self.buffer_size = fps * duration_secs  # Total frames to keep
        self.frames = deque(maxlen=self.buffer_size)  # Auto-removes oldest when full
        self.frame_width = None
        self.frame_height = None

    def add_frame(self, frame: np.ndarray):
        """
        Add a frame to the buffer

        Args:
            frame: Input frame (BGR format)
        """
        if frame is None:
            return

        # Store frame dimensions on first frame
        if self.frame_width is None:
            self.frame_height, self.frame_width = frame.shape[:2]

        # Add frame to buffer (oldest frame auto-removed when buffer is full)
        self.frames.append(frame.copy())

    def save_video(self, output_path: Optional[str] = None, filename: Optional[str] = None) -> str:
        """
        Save buffered frames to a video file

        Args:
            output_path: Directory to save video (default: system temp)
            filename: Custom filename (default: auto-generated)

        Returns:
            Path to saved video file
        """
        if len(self.frames) == 0:
            raise ValueError("No frames in buffer to save")

        if self.frame_width is None or self.frame_height is None:
            raise ValueError("Frame dimensions not set")

        # Generate output path
        if output_path is None:
            output_path = tempfile.gettempdir()

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"theft_evidence_{timestamp}.mp4"

        video_path = os.path.join(output_path, filename)

        try:
            # Initialize video writer with MP4 codec
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(
                video_path,
                fourcc,
                self.fps,
                (self.frame_width, self.frame_height)
            )

            if not out.isOpened():
                # Fallback to MJPEG codec
                fourcc = cv2.VideoWriter_fourcc(*'MJPG')
                out = cv2.VideoWriter(
                    video_path,
                    fourcc,
                    self.fps,
                    (self.frame_width, self.frame_height)
                )

            # Write all frames from buffer
            for frame in self.frames:
                # Resize frame if necessary
                if frame.shape[:2] != (self.frame_height, self.frame_width):
                    frame = cv2.resize(frame, (self.frame_width, self.frame_height))
                out.write(frame)

            out.release()
            print(f"✅ Evidence video saved: {video_path}")
            return video_path

        except Exception as e:
            print(f"❌ Error saving evidence video: {str(e)}")
            raise

    def get_buffer_info(self) -> Dict:
        """
        Get information about current buffer state

        Returns:
            Dictionary with buffer statistics
        """
        return {
            'frames_in_buffer': len(self.frames),
            'max_frames': self.buffer_size,
            'buffer_duration_secs': len(self.frames) / self.fps if self.fps > 0 else 0,
            'target_duration_secs': self.duration_secs,
            'is_full': len(self.frames) == self.buffer_size
        }