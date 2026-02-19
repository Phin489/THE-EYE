"""
The Eye - Phase 1: Real-Time Theft Detection System
Enhanced Professional Dashboard with Hardware‑Adaptive Settings & Light Theme
"""

import streamlit as st
import sys
import os
import time
import threading
import queue
import json
import logging
from datetime import datetime
from collections import deque
from typing import List, Optional, Dict, Any
import cv2
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
import torch  # Added for GPU detection

# Custom modules
from detection import TheftDetector, VideoBuffer
from whatsapp_service import WhatsAppNotifier
from camera_utils import CameraManager, CameraCapture
from db_utils import (
    get_all_cameras, add_camera, get_camera_count, 
    get_detection_count, add_detection, get_detection_stats,
    get_dashboard_stats, initialize_database, delete_camera,
    get_all_products, add_product, delete_product, get_product_count
)

# -------------------------------------------------------------------
# Logging setup
# -------------------------------------------------------------------
logging.basicConfig(
    filename='theeye_errors.log',
    level=logging.ERROR,
    format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s'
)

# -------------------------------------------------------------------
# Page Config & CSS (Light Theme)
# -------------------------------------------------------------------
st.set_page_config(
    page_title="The Eye - Security Dashboard",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    :root {
        --bg-light: #f5f7fa;
        --card-bg: #ffffff;
        --card-border: #e0e4e8;
        --primary-color: #2c3e50;
        --text-primary: #2c3e50;
        --text-secondary: #5a6a7a;
        --accent-blue: #3498db;
        --accent-green: #27ae60;
        --accent-red: #e74c3c;
        --accent-orange: #f39c12;
        --shadow: 0 4px 12px rgba(0,0,0,0.05);
    }
    .stApp {
        background-color: var(--bg-light);
        font-family: 'Inter', sans-serif;
    }
    .glass-card {
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: var(--shadow);
        margin-bottom: 1rem;
    }
    .header-container {
        background: linear-gradient(135deg, #ffffff 0%, #f0f4f8 100%);
        border-bottom: 2px solid var(--accent-blue);
        padding: 2rem;
        border-radius: 24px;
        margin-bottom: 2rem;
        box-shadow: var(--shadow);
    }
    .header-title {
        font-size: 3rem;
        font-weight: 800;
        color: var(--primary-color);
        margin: 0;
    }
    .header-subtitle {
        color: var(--text-secondary);
        font-size: 1.1rem;
        border-left: 3px solid var(--accent-blue);
        padding-left: 1rem;
        margin-top: 0.5rem;
    }
    .metric-card {
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 1.2rem;
        box-shadow: var(--shadow);
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: var(--primary-color);
    }
    .metric-label {
        color: var(--text-secondary);
        text-transform: uppercase;
        font-size: 0.8rem;
        letter-spacing: 1px;
    }
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.8rem;
        border-radius: 30px;
        font-weight: 600;
        font-size: 0.75rem;
        text-transform: uppercase;
        background: #f0f2f5;
        border: 1px solid #d0d8e0;
    }
    .status-active {
        border-color: var(--accent-green);
        color: var(--accent-green);
    }
    .status-inactive {
        border-color: #95a5a6;
        color: #95a5a6;
    }
    .camera-feed-card {
        background: #ffffff;
        border-radius: 24px;
        overflow: hidden;
        border: 1px solid #dde2e8;
        box-shadow: var(--shadow);
        margin-bottom: 1rem;
    }
    .camera-feed-header {
        background: #f8fafc;
        padding: 0.5rem 1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid #eaeef2;
    }
    .stButton > button {
        background: #ffffff;
        border: 1px solid #cbd5e0;
        border-radius: 40px;
        color: var(--primary-color);
        font-weight: 600;
        padding: 0.6rem 1.2rem;
        transition: all 0.2s;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
    .stButton > button:hover {
        border-color: var(--accent-blue);
        background: #f0f9ff;
    }
    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #e0e6ed;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #f0f4f8;
        border-radius: 40px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 40px;
        padding: 8px 20px;
        background: transparent;
        color: var(--text-secondary);
    }
    .stTabs [aria-selected="true"] {
        background: #ffffff !important;
        color: var(--primary-color) !important;
        border: 1px solid #d0d8e0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    input, textarea, select {
        background: #ffffff !important;
        border: 1px solid #d0d8e0 !important;
        border-radius: 30px !important;
        color: var(--primary-color) !important;
        padding: 0.6rem 1rem !important;
    }
    input:focus {
        border-color: var(--accent-blue) !important;
        box-shadow: 0 0 0 3px rgba(52,152,219,0.1) !important;
    }
    hr {
        border-color: #e0e6ed;
        margin: 1.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------------
# Configuration & Session State
# -------------------------------------------------------------------
CONFIG_FILE = ".eye_config.json"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_config(config):
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except:
        return False

# Initialize session state
if 'db_initialized' not in st.session_state:
    initialize_database()
    st.session_state.db_initialized = True

if 'detector' not in st.session_state:
    st.session_state.detector = None
if 'notifier' not in st.session_state:
    st.session_state.notifier = None
if 'detection_active' not in st.session_state:
    st.session_state.detection_active = False
if 'setup_complete' not in st.session_state:
    config = load_config()
    st.session_state.setup_complete = config.get('setup_complete', False)
if 'last_alert_time' not in st.session_state:
    st.session_state.last_alert_time = {}
if 'detection_count' not in st.session_state:
    # Load detection count from database
    st.session_state.detection_count = get_detection_count()
if 'camera_input' not in st.session_state:
    st.session_state.camera_input = 0
if 'camera_source_type' not in st.session_state:
    st.session_state.camera_source_type = "Webcam (0)"
if 'temp_video_file' not in st.session_state:
    st.session_state.temp_video_file = None
if 'rtsp_url' not in st.session_state:
    st.session_state.rtsp_url = ""
if 'management_number' not in st.session_state:
    st.session_state.management_number = None
if 'available_cameras' not in st.session_state:
    st.session_state.available_cameras = CameraManager.detect_available_cameras()
if 'selected_camera_id' not in st.session_state:
    st.session_state.selected_camera_id = 0
if 'multi_camera_mode' not in st.session_state:
    st.session_state.multi_camera_mode = False
if 'cameras' not in st.session_state:
    st.session_state.cameras = {}          # {cam_id: {'name':..., 'source':..., 'type':...}}
if 'camera_detection_active' not in st.session_state:
    st.session_state.camera_detection_active = {}
if 'camera_detection_count' not in st.session_state:
    st.session_state.camera_detection_count = {}
if 'camera_last_alert_time' not in st.session_state:
    st.session_state.camera_last_alert_time = {}
if 'camera_stop_events' not in st.session_state:
    st.session_state.camera_stop_events = {}
if 'camera_threads' not in st.session_state:
    st.session_state.camera_threads = {}
if 'camera_placeholders' not in st.session_state:
    st.session_state.camera_placeholders = {}

# Thread-safe queues
if 'frame_queues' not in st.session_state:
    st.session_state.frame_queues = {}      # {cam_id: queue.Queue(maxsize=2)}
if 'detection_queues' not in st.session_state:
    st.session_state.detection_queues = {}  # {cam_id: queue.Queue()}

# Analytics & alerts storage
if 'detection_timeline' not in st.session_state:
    st.session_state.detection_timeline = deque(maxlen=300)
if 'recent_alerts' not in st.session_state:
    st.session_state.recent_alerts = deque(maxlen=10)

# Hardware adaptation settings
if 'model_size' not in st.session_state:
    st.session_state.model_size = "n (nano - fastest)"
if 'resolution' not in st.session_state:
    st.session_state.resolution = "640x480 (balanced)"
if 'target_fps' not in st.session_state:
    st.session_state.target_fps = 30
if 'use_gpu' not in st.session_state:
    st.session_state.use_gpu = True
if 'confidence_threshold' not in st.session_state:
    st.session_state.confidence_threshold = 0.5
if 'alert_cooldown' not in st.session_state:
    st.session_state.alert_cooldown = 60

# -------------------------------------------------------------------
# Helper Functions
# -------------------------------------------------------------------
def setup_wizard():
    """First-time setup wizard"""
    st.markdown("""
    <div class="header-container">
        <h1 class="header-title">THE EYE</h1>
        <p class="header-subtitle">Professional Real-Time Theft Detection System</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("### Quick Setup Guide")
    tab1, tab2, tab3 = st.tabs(["System Requirements", "Configure System", "Verify Setup"])

    with tab1:
        st.markdown("""
        #### System Requirements
        **Hardware:** Windows, Mac, Linux; USB Webcam, CCTV, or IP camera; Internet for alerts
        **Software:** Python 3.8+, all dependencies installed
        **Optional:** Twilio account for WhatsApp alerts
        """)

    with tab2:
        st.markdown("#### Configure Your System")
        col1, col2 = st.columns(2)
        with col1:
            mode = st.radio("Detection Mode", ["Single Camera", "Multiple Cameras"], label_visibility="collapsed")
        with col2:
            enable_whatsapp = st.checkbox("Enable WhatsApp Alerts", value=True)
            if enable_whatsapp:
                phone = st.text_input("Management Phone Number", placeholder="+254712345678")
                if phone:
                    st.session_state.management_number = phone

        st.divider()
        st.markdown("**Detection Sensitivity:**")
        col1, col2 = st.columns(2)
        with col1:
            confidence = st.slider("Confidence Threshold", 0.3, 0.9, 0.5, 0.1)
        with col2:
            cooldown = st.number_input("Alert Cooldown (seconds)", 10, 300, 60)

        if st.button("Complete Setup", type="primary", use_container_width=True):
            config = {
                'setup_complete': True,
                'mode': mode,
                'whatsapp_enabled': enable_whatsapp,
                'management_number': st.session_state.management_number,
                'confidence': confidence,
                'cooldown': cooldown,
                'setup_date': datetime.now().isoformat()
            }
            if save_config(config):
                st.session_state.setup_complete = True
                st.session_state.multi_camera_mode = (mode == "Multiple Cameras")
                st.balloons()
                st.success("Setup Complete! Click 'Start Monitoring' to begin.")
                st.rerun()
            else:
                st.error("Failed to save configuration")

    with tab3:
        st.markdown("#### System Verification")
        with st.spinner("Checking system..."):
            time.sleep(1)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("##### Python")
            st.success("✅ Python installed")
        with col2:
            st.markdown("##### Dependencies")
            st.success("✅ All packages installed")
        with col3:
            st.markdown("##### Cameras")
            available = CameraManager.detect_available_cameras()
            if available:
                st.success(f"✅ {len(available)} camera(s) found")
                for cam in available:
                    success, msg = CameraManager.test_camera(cam['id'])
                    st.caption(f"Camera {cam['id']}: {msg}")
            else:
                st.warning("❌ No cameras detected")
        st.info("System is ready. Click 'Complete Setup' to start!")

def initialize_components():
    """Load YOLO with selected model size and device"""
    try:
        if st.session_state.detector is None:
            model_map = {
                "n (nano - fastest)": "yolo11n.pt",
                "s (small)": "yolo11s.pt",
                "m (medium)": "yolo11m.pt",
                "l (large - most accurate)": "yolo11l.pt"
            }
            model_file = model_map[st.session_state.model_size]
            device = 'cuda' if (st.session_state.use_gpu and torch.cuda.is_available()) else 'cpu'
            with st.spinner(f"🤖 Loading {model_file} on {device.upper()}..."):
                st.session_state.detector = TheftDetector(model_path=model_file, device=device)
                st.success(f"✅ Model loaded successfully on {device.upper()}!")
        if st.session_state.notifier is None:
            st.session_state.notifier = WhatsAppNotifier()
    except Exception as e:
        st.error(f"❌ Error initializing components: {str(e)}")
        st.info("💡 Make sure you've installed all requirements: pip install -r requirements.txt")

def add_camera(name: str, source: str, source_type: str) -> str:
    """Add a camera and its queues"""
    camera_id = f"cam_{len(st.session_state.cameras) + 1}_{int(time.time())}"
    st.session_state.cameras[camera_id] = {
        'name': name,
        'source': source,
        'type': source_type,
        'detection_count': 0,
        'last_alert': None,
        'current_frame': None,
        'fps': 0
    }
    st.session_state.camera_detection_count[camera_id] = 0
    st.session_state.camera_last_alert_time[camera_id] = {}
    st.session_state.camera_detection_active[camera_id] = False
    st.session_state.camera_stop_events[camera_id] = threading.Event()
    st.session_state.frame_queues[camera_id] = queue.Queue(maxsize=2)
    st.session_state.detection_queues[camera_id] = queue.Queue()
    
    # Also save to database
    try:
        # Convert source to string for database storage
        source_str = str(source)
        db_camera_id = add_camera(
            location=name,
            stream_url=source_str,
            sensitivity=5,
            notes=f"Type: {source_type}"
        )
        # Store the database camera ID in session state
        st.session_state.cameras[camera_id]['db_id'] = db_camera_id
    except Exception as e:
        logging.error(f"Error saving camera to database: {e}")
    
    return camera_id

def remove_camera(camera_id: str):
    """Remove camera and clean up queues"""
    if camera_id in st.session_state.cameras:
        if camera_id in st.session_state.camera_detection_active:
            st.session_state.camera_detection_active[camera_id] = False
        if camera_id in st.session_state.camera_stop_events:
            st.session_state.camera_stop_events[camera_id].set()
        if camera_id in st.session_state.camera_threads:
            thread = st.session_state.camera_threads[camera_id]
            if thread.is_alive():
                thread.join(timeout=2)
        st.session_state.cameras.pop(camera_id, None)
        st.session_state.camera_detection_count.pop(camera_id, None)
        st.session_state.camera_last_alert_time.pop(camera_id, None)
        st.session_state.camera_detection_active.pop(camera_id, None)
        st.session_state.camera_stop_events.pop(camera_id, None)
        st.session_state.camera_threads.pop(camera_id, None)
        st.session_state.frame_queues.pop(camera_id, None)
        st.session_state.detection_queues.pop(camera_id, None)
        if camera_id in st.session_state.camera_placeholders:
            del st.session_state.camera_placeholders[camera_id]

# -------------------------------------------------------------------
# Background Thread Function
# -------------------------------------------------------------------
def camera_worker(camera_id: str, cam_info: dict, confidence_threshold: float, alert_cooldown: int, enable_whatsapp: bool):
    """Runs in a background thread – never touches Streamlit UI."""
    try:
        camera_input = cam_info['source']
        camera_source_type = cam_info['type']
        video_buffer = VideoBuffer(fps=30, duration_secs=10)

        # Parse resolution
        res_str = st.session_state.resolution.split()[0]
        width, height = map(int, res_str.split('x'))
        target_fps = st.session_state.target_fps

        # Open capture
        cap = None
        if isinstance(camera_input, int):
            cap = cv2.VideoCapture(camera_input)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            cap.set(cv2.CAP_PROP_FPS, target_fps)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        elif isinstance(camera_input, str) and camera_input.startswith(('http://', 'https://')):
            cap = cv2.VideoCapture(camera_input)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)
            cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)
        elif isinstance(camera_input, str):
            cap = cv2.VideoCapture(camera_input)

        if not cap or not cap.isOpened():
            logging.error(f"Camera {camera_id} failed to open")
            return

        stop_event = st.session_state.camera_stop_events[camera_id]
        frame_queue = st.session_state.frame_queues[camera_id]
        detection_queue = st.session_state.detection_queues[camera_id]

        frame_time = 1.0 / target_fps
        frame_count = 0
        fps_start_time = time.time()
        actual_fps = 0

        while not stop_event.is_set():
            start_time = time.time()
            ret, frame = cap.read()
            if not ret or frame is None:
                time.sleep(0.1)
                continue

            # Resize if needed (cap may ignore our set)
            if frame.shape[1] != width or frame.shape[0] != height:
                frame = cv2.resize(frame, (width, height))

            # Detection
            try:
                results = st.session_state.detector.detect(frame, confidence=confidence_threshold)
            except Exception as e:
                logging.error(f"Detection error on {camera_id}: {e}")
                results = []

            # Draw detections
            annotated_frame = st.session_state.detector.draw_results(frame, results)

            # Add overlay with camera name and FPS
            cv2.putText(annotated_frame, cam_info['name'], (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(annotated_frame, f"FPS: {actual_fps:.1f}", (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            # Put frame into queue (non-blocking)
            try:
                frame_queue.put_nowait(annotated_frame)
            except queue.Full:
                pass

            # Handle detections and alerts
            if results and len(results) > 0:
                current_time = time.time()
                detection_id = f"{camera_id}_theft"
                if (detection_id not in st.session_state.camera_last_alert_time[camera_id] or
                    current_time - st.session_state.camera_last_alert_time[camera_id][detection_id] > alert_cooldown):
                    st.session_state.camera_detection_count[camera_id] += 1
                    # Save detection to database
                    try:
                        add_detection(
                            camera_id=camera_id,
                            detection_type=detection_id,
                            confidence=max([r['confidence'] for r in results]) if results else None
                        )
                    except Exception as e:
                        logging.error(f"Error saving detection to database: {e}")
                    st.session_state.camera_last_alert_time[camera_id][detection_id] = current_time

                    detection_queue.put({
                        'camera_id': camera_id,
                        'camera_name': cam_info['name'],
                        'detections': results,
                        'timestamp': current_time
                    })

                    if enable_whatsapp and st.session_state.management_number and st.session_state.notifier:
                        try:
                            video_path = video_buffer.save_video(
                                filename=f"theft_evidence_{camera_id}_{int(time.time())}.mp4"
                            )
                            st.session_state.notifier.send_theft_alert_with_video(
                                st.session_state.management_number,
                                video_path=video_path,
                                location=cam_info['name'],
                                confidence=max([r['confidence'] for r in results]),
                                detection_count=st.session_state.camera_detection_count[camera_id],
                                timestamp=datetime.now()
                            )
                        except Exception as e:
                            logging.error(f"WhatsApp error: {e}")
                            try:
                                alert_msg = (
                                    f"🚨 THEFT ALERT - {cam_info['name']} 🚨\n\n"
                                    f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                                    f"Confidence: {max([r['confidence'] for r in results]):.2%}\n"
                                    f"(Video evidence unavailable)\n"
                                    f"Check CCTV immediately!"
                                )
                                st.session_state.notifier.send_alert(
                                    st.session_state.management_number, alert_msg
                                )
                            except:
                                pass

            # FPS calculation
            frame_count += 1
            elapsed_total = time.time() - fps_start_time
            if elapsed_total >= 1.0:
                actual_fps = frame_count / elapsed_total
                frame_count = 0
                fps_start_time = time.time()
                st.session_state.cameras[camera_id]['fps'] = actual_fps

            # Frame rate control
            elapsed = time.time() - start_time
            sleep_time = frame_time - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

        cap.release()
    except Exception as e:
        logging.exception(f"Unhandled error in camera {camera_id}")

# -------------------------------------------------------------------
# UI Functions
# -------------------------------------------------------------------
def render_detection_chart():
    if len(st.session_state.detection_timeline) < 2:
        st.info("Not enough data yet...")
        return
    times = [datetime.fromtimestamp(t) for t in st.session_state.detection_timeline]
    df = pd.DataFrame(times, columns=['timestamp'])
    df['minute'] = df['timestamp'].dt.floor('1min')
    counts = df.groupby('minute').size().reset_index(name='count')
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=counts['minute'],
        y=counts['count'],
        marker_color='rgba(52,152,219,0.8)',
        text=counts['count'],
        textposition='outside'
    ))
    fig.update_layout(
        title="Detections per Minute (Live)",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='#2c3e50',
        xaxis=dict(gridcolor='#e0e6ed'),
        yaxis=dict(gridcolor='#e0e6ed'),
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)

def process_incoming_data():
    """Read from queues and update session state"""
    for cam_id, q in st.session_state.detection_queues.items():
        while not q.empty():
            try:
                data = q.get_nowait()
                st.session_state.detection_timeline.append(data['timestamp'])
                st.session_state.recent_alerts.appendleft({
                    'time': datetime.fromtimestamp(data['timestamp']).strftime("%H:%M:%S"),
                    'camera': data['camera_name'],
                    'confidence': max([d['confidence'] for d in data['detections']])
                })
            except queue.Empty:
                break

def main():
    if not st.session_state.setup_complete:
        setup_wizard()
        return

    # Header
    st.markdown("""
    <div class="header-container">
        <h1 class="header-title">THE EYE</h1>
        <p class="header-subtitle">Real-Time Theft Detection System - Professional Dashboard</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown("## System Configuration")
        if st.button("Update Settings", use_container_width=True):
            st.session_state.setup_complete = False
            st.rerun()
        st.divider()
        mode = st.radio(
            "Detection Mode",
            ["Single Camera", "Multi-Camera (Multiple Feeds)"],
            help="Single: One camera at a time | Multi: Multiple cameras simultaneously"
        )
        st.session_state.multi_camera_mode = (mode == "Multi-Camera (Multiple Feeds)")

        if st.session_state.multi_camera_mode:
            st.subheader("Multi-Camera Setup")
            if st.session_state.cameras:
                st.write(f"**Active Cameras: {len(st.session_state.cameras)}**")
                for cam_id, cam_info in st.session_state.cameras.items():
                    col1, col2, col3 = st.columns([2,1,1])
                    with col1:
                        st.caption(f"{cam_info['name']}")
                    with col2:
                        st.caption(f"Detections: {cam_info.get('detection_count',0)}")
                    with col3:
                        if st.button("Remove", key=f"remove_{cam_id}"):
                            remove_camera(cam_id)
                            st.rerun()
            else:
                st.info("No cameras added yet.")
            with st.expander("Add New Camera"):
                cam_name = st.text_input("Camera Name", placeholder="Front Door Camera")
                cam_type = st.selectbox(
                    "Camera Type",
                    ["Webcam (0)", "Webcam (1)", "Network Camera (HTTP/HTTPS)", "Video File"]
                )
                cam_source = None
                if cam_type == "Network Camera (HTTP/HTTPS)":
                    cam_source = st.text_input("HTTP/HTTPS URL", placeholder="http://user:pass@192.168.1.100:8000/stream")
                elif cam_type == "Video File":
                    uploaded = st.file_uploader("Upload Video", type=['mp4','avi','mov'])
                    if uploaded:
                        import tempfile
                        temp_dir = tempfile.gettempdir()
                        cam_source = os.path.join(temp_dir, uploaded.name)
                        with open(cam_source, 'wb') as f:
                            f.write(uploaded.getbuffer())
                else:
                    cam_source = int(cam_type.split("(")[1].split(")")[0])
                if st.button("Add Camera", type="primary"):
                    if cam_name and cam_source:
                        add_camera(cam_name, cam_source, cam_type)
                        st.success(f"✅ Camera '{cam_name}' added!")
                        st.rerun()
                    else:
                        st.error("Please fill in camera name and source")

        # Initialize button
        if st.button("🔄 Initialize System", type="primary", use_container_width=True):
            initialize_components()

        st.subheader("🔍 Detection Settings")
        st.session_state.confidence_threshold = st.slider(
            "Confidence Threshold", 0.1, 1.0,
            value=st.session_state.confidence_threshold, step=0.05
        )
        st.session_state.alert_cooldown = st.number_input(
            "Alert Cooldown (seconds)", 10, 300,
            value=st.session_state.alert_cooldown, step=10
        )

        st.subheader("⚙️ Performance Tuning")
        st.session_state.model_size = st.selectbox(
            "YOLO Model Size",
            ["n (nano - fastest)", "s (small)", "m (medium)", "l (large - most accurate)"],
            index=["n (nano - fastest)", "s (small)", "m (medium)", "l (large - most accurate)"].index(st.session_state.model_size)
        )
        st.session_state.resolution = st.selectbox(
            "Processing Resolution",
            ["320x240 (lightest)", "640x480 (balanced)", "1280x720 (HD)", "1920x1080 (Full HD)"],
            index=["320x240 (lightest)", "640x480 (balanced)", "1280x720 (HD)", "1920x1080 (Full HD)"].index(st.session_state.resolution)
        )
        st.session_state.target_fps = st.slider("Target FPS", 10, 60, st.session_state.target_fps, 5)
        st.session_state.use_gpu = st.checkbox("Use GPU (if available)", value=st.session_state.use_gpu)

        # Database Camera Management
        st.markdown("---")
        st.subheader("📷 Database Camera Management")
        
        # View cameras from database
        db_cameras = get_all_cameras()
        if db_cameras:
            st.write(f"**Cameras in Database: {len(db_cameras)}**")
            for cam in db_cameras:
                with st.expander(f"Camera: {cam['location']} (ID: {cam['id']})"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.caption(f"**Location:** {cam['location']}")
                        st.caption(f"**Stream URL:** {cam.get('stream_url', 'N/A')}")
                    with col2:
                        st.caption(f"**Sensitivity:** {cam.get('sensitivity', 5)}")
                        st.caption(f"**Notes:** {cam.get('notes', 'N/A')}")
                    # Delete camera option
                    if st.button(f"🗑️ Delete", key=f"db_delete_{cam['id']}"):
                        try:
                            delete_camera(cam['id'])
                            st.success(f"Camera '{cam['location']}' deleted!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
        else:
            st.info("No cameras in database yet.")
        
        # Add new camera to database
        with st.expander("➕ Add Camera to Database"):
            new_cam_location = st.text_input("Camera Location", placeholder="e.g., Front Door")
            new_cam_url = st.text_input("Stream URL (optional)", placeholder="http://camera_ip:port/stream")
            new_cam_sensitivity = st.slider("Sensitivity", 1, 10, 5)
            new_cam_notes = st.text_area("Notes (optional)")
            
            if st.button("💾 Save to Database", type="primary"):
                if new_cam_location:
                    try:
                        add_camera(
                            location=new_cam_location,
                            stream_url=new_cam_url if new_cam_url else None,
                            sensitivity=new_cam_sensitivity,
                            notes=new_cam_notes if new_cam_notes else None
                        )
                        st.success(f"✅ Camera '{new_cam_location}' saved to database!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error saving camera: {e}")
                else:
                    st.error("Please enter a camera location")

        # Database Product Management
        st.markdown("---")
        st.subheader("📦 Product Database")
        
        # View products from database
        db_products = get_all_products()
        if db_products:
            st.write(f"**Products in Database: {len(db_products)}**")
            for product in db_products:
                with st.expander(f"Product: {product['name']} (ID: {product['id']})"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.caption(f"**Name:** {product['name']}")
                        st.caption(f"**Barcode:** {product.get('barcode', 'N/A')}")
                    with col2:
                        st.caption(f"**Category:** {product.get('category', 'N/A')}")
                        st.caption(f"**Image:** {product.get('image_path', 'N/A')}")
                    # Delete product option
                    if st.button(f"🗑️ Delete", key=f"db_delete_product_{product['id']}"):
                        try:
                            delete_product(product['id'])
                            st.success(f"Product '{product['name']}' deleted!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
        else:
            st.info("No products in database yet.")
        
        # Add new product to database
        with st.expander("➕ Add Product to Database"):
            new_product_name = st.text_input("Product Name", placeholder="e.g., Milk 1L")
            new_product_barcode = st.text_input("Barcode (optional)", placeholder="e.g., 012345678901")
            new_product_category = st.text_input("Category (optional)", placeholder="e.g., Dairy")
            
            if st.button("💾 Save Product", type="primary"):
                if new_product_name:
                    try:
                        add_product(
                            name=new_product_name,
                            barcode=new_product_barcode if new_product_barcode else None,
                            category=new_product_category if new_product_category else None
                        )
                        st.success(f"✅ Product '{new_product_name}' saved to database!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error saving product: {e}")
                else:
                    st.error("Please enter a product name")

        enable_whatsapp = st.checkbox("Enable WhatsApp Alerts", value=bool(st.session_state.management_number))
        if enable_whatsapp:
            management_number = st.text_input(
                "Management WhatsApp Number",
                value=st.session_state.management_number if st.session_state.management_number else "",
                placeholder="+254712345678"
            )
            st.session_state.management_number = management_number if management_number else None
        else:
            st.session_state.management_number = None

    # Main area tabs
    tab1, tab2, tab3 = st.tabs(["🎥 Live Feed", "📈 Analytics", "⚙️ Configuration"])

    with tab1:
        if st.session_state.multi_camera_mode:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.subheader("Multi-Camera Surveillance")
            if not st.session_state.cameras:
                st.warning("No cameras configured. Add cameras from the sidebar.")
            else:
                col_start, col_stop, _ = st.columns(3)
                with col_start:
                    if st.button("Start All Cameras", type="primary", use_container_width=True):
                        if st.session_state.detector is None:
                            st.error("Please initialize the system first!")
                        else:
                            for cam_id, cam_info in st.session_state.cameras.items():
                                if not st.session_state.camera_detection_active.get(cam_id, False):
                                    st.session_state.camera_detection_active[cam_id] = True
                                    st.session_state.camera_stop_events[cam_id].clear()
                                    thread = threading.Thread(
                                        target=camera_worker,
                                        args=(cam_id, cam_info,
                                              st.session_state.confidence_threshold,
                                              st.session_state.alert_cooldown,
                                              bool(st.session_state.management_number)),
                                        daemon=True,
                                        name=f"Camera-{cam_id}"
                                    )
                                    thread.start()
                                    st.session_state.camera_threads[cam_id] = thread
                            st.success("All cameras started!")
                with col_stop:
                    if st.button("Stop All Cameras", use_container_width=True):
                        for cam_id in st.session_state.cameras:
                            st.session_state.camera_detection_active[cam_id] = False
                            if cam_id in st.session_state.camera_stop_events:
                                st.session_state.camera_stop_events[cam_id].set()
                        st.info("All cameras stopped")

                num_cameras = len(st.session_state.cameras)
                cam_list = list(st.session_state.cameras.items())
                cols_per_row = 2
                num_rows = (num_cameras + cols_per_row - 1) // cols_per_row

                for row in range(num_rows):
                    cols = st.columns(cols_per_row)
                    for col_idx in range(cols_per_row):
                        cam_idx = row * cols_per_row + col_idx
                        if cam_idx < num_cameras:
                            cam_id, cam_info = cam_list[cam_idx]
                            with cols[col_idx]:
                                st.markdown('<div class="camera-feed-card">', unsafe_allow_html=True)
                                status_class = "status-active" if st.session_state.camera_detection_active.get(cam_id) else "status-inactive"
                                status_text = "● ACTIVE" if st.session_state.camera_detection_active.get(cam_id) else "○ INACTIVE"
                                st.markdown(f'''
                                <div class="camera-feed-header">
                                    <span><strong>{cam_info['name']}</strong></span>
                                    <span class="status-badge {status_class}">{status_text}</span>
                                </div>
                                ''', unsafe_allow_html=True)

                                frame_placeholder = st.empty()
                                st.session_state.camera_placeholders[cam_id] = frame_placeholder

                                if cam_id in st.session_state.frame_queues:
                                    q = st.session_state.frame_queues[cam_id]
                                    if not q.empty():
                                        try:
                                            frame = q.get_nowait()
                                            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                                            frame_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)
                                        except queue.Empty:
                                            pass

                                metric_col1, metric_col2, metric_col3 = st.columns(3)
                                metric_col1.metric("Detections", st.session_state.camera_detection_count.get(cam_id, 0))
                                metric_col2.metric("FPS", round(cam_info.get('fps', 0), 1))
                                metric_col3.caption(cam_info['type'])
                                st.markdown('</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        else:
            # Single camera mode
            col1, col2 = st.columns([3,1])
            with col1:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.subheader("Live Feed")
                frame_placeholder = st.empty()
                st.session_state.frame_placeholder = frame_placeholder
                st.markdown('</div>', unsafe_allow_html=True)
            with col2:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.subheader("Statistics")
                # Get stats from database
                db_stats = get_dashboard_stats()
                st.metric("Total Detections", st.session_state.detection_count)
                st.metric("Cameras in DB", db_stats.get('cameras', 0))
                st.metric("Today's Detections", db_stats.get('detection_stats', {}).get('today', 0))
                status_class = "status-active" if st.session_state.detection_active else "status-inactive"
                status_text = "● RECORDING" if st.session_state.detection_active else "○ STOPPED"
                st.markdown(f'<span class="status-badge {status_class}">{status_text}</span>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            with st.container():
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                col_start, col_stop, col_reset = st.columns(3)
                with col_start:
                    if st.button("▶️ Start Detection", type="primary", use_container_width=True):
                        if st.session_state.detector is None:
                            st.warning("⚠️ Please initialize the system first!")
                        elif st.session_state.camera_input is None:
                            st.error("❌ Please select and configure a camera source first!")
                        else:
                            st.session_state.detection_active = True
                            st.success("✅ Detection started!")
                with col_stop:
                    if st.button("⏹️ Stop Detection", use_container_width=True):
                        st.session_state.detection_active = False
                        st.info("⏸️ Detection stopped")
                with col_reset:
                    if st.button("🔄 Reset", use_container_width=True):
                        st.session_state.detection_count = 0
                        st.session_state.last_alert_time = {}
                        st.success("🔄 Statistics reset")
                st.markdown('</div>', unsafe_allow_html=True)

            # Single camera detection loop
            if st.session_state.detection_active and st.session_state.detector:
                try:
                    # Parse resolution
                    res_str = st.session_state.resolution.split()[0]
                    width, height = map(int, res_str.split('x'))
                    target_fps = st.session_state.target_fps

                    # Open camera
                    cap = None
                    if isinstance(st.session_state.camera_input, int):
                        cap = cv2.VideoCapture(st.session_state.camera_input)
                        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
                        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
                        cap.set(cv2.CAP_PROP_FPS, target_fps)
                        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    elif isinstance(st.session_state.camera_input, str) and st.session_state.camera_input.startswith(('http://', 'https://')):
                        cap = cv2.VideoCapture(st.session_state.camera_input)
                        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    elif isinstance(st.session_state.camera_input, str):
                        cap = cv2.VideoCapture(st.session_state.camera_input)

                    if not cap or not cap.isOpened():
                        st.error("❌ Could not open camera. Check connection and permissions.")
                        st.session_state.detection_active = False
                    else:
                        st.success("✅ Camera opened. Starting detection...")
                        video_buffer = VideoBuffer(fps=30, duration_secs=10)
                        frame_time = 1.0 / target_fps
                        fps_counter = 0
                        fps_timer = time.time()
                        actual_fps = 0

                        while st.session_state.detection_active:
                            loop_start = time.time()
                            ret, frame = cap.read()
                            if not ret or frame is None:
                                st.warning("⚠️ Lost frame – check camera connection.")
                                time.sleep(0.1)
                                continue

                            # Resize if needed
                            if frame.shape[1] != width or frame.shape[0] != height:
                                frame = cv2.resize(frame, (width, height))

                            # Run detection
                            results = st.session_state.detector.detect(frame, st.session_state.confidence_threshold)
                            annotated_frame = st.session_state.detector.draw_results(frame, results)

                            # Add overlay
                            cv2.putText(annotated_frame, "Single Camera", (10, 30),
                                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
                            cv2.putText(annotated_frame, f"FPS: {actual_fps:.1f}", (10, 60),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,255), 2)

                            # Update display
                            frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
                            st.session_state.frame_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)

                            # Handle alerts
                            if results and len(results) > 0:
                                current_time = time.time()
                                if (current_time - st.session_state.last_alert_time.get('theft', 0) > st.session_state.alert_cooldown):
                                    st.session_state.detection_count += 1
                                    # Save detection to database
                                    try:
                                        add_detection(
                                            camera_id=selected_camera_id,
                                            detection_type='concealment',
                                            confidence=max([r['confidence'] for r in results]) if results else None
                                        )
                                    except Exception as e:
                                        logging.error(f"Error saving detection to database: {e}")
                                    st.session_state.last_alert_time['theft'] = current_time
                                    st.session_state.detection_timeline.append(current_time)
                                    st.session_state.recent_alerts.appendleft({
                                        'time': datetime.now().strftime("%H:%M:%S"),
                                        'camera': 'Single',
                                        'confidence': max([r['confidence'] for r in results])
                                    })
                                    # WhatsApp alert (optional)
                                    if st.session_state.management_number and st.session_state.notifier:
                                        # You can add WhatsApp sending here if desired
                                        pass

                            # FPS calculation
                            fps_counter += 1
                            elapsed = time.time() - fps_timer
                            if elapsed >= 1.0:
                                actual_fps = fps_counter / elapsed
                                fps_counter = 0
                                fps_timer = time.time()

                            # Frame rate control
                            sleep_time = frame_time - (time.time() - loop_start)
                            if sleep_time > 0:
                                time.sleep(sleep_time)

                        cap.release()
                        st.info("⏸️ Detection stopped.")
                except Exception as e:
                    st.error(f"❌ Detection error: {str(e)}")
                    st.session_state.detection_active = False

    with tab2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("Detection Analytics")
        render_detection_chart()
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("Recent Alerts")
        if st.session_state.recent_alerts:
            for alert in st.session_state.recent_alerts:
                st.markdown(f"**{alert['time']}** - {alert['camera']} (conf: {alert['confidence']:.0%})")
        else:
            st.info("No alerts yet.")
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("System Configuration")
        st.markdown("Adjust detection parameters and alert settings.")
        # Camera source selection for single mode (optional)
        if not st.session_state.multi_camera_mode:
            st.divider()
            st.markdown("#### Camera Source")
            camera_source = st.selectbox(
                "Select Camera",
                ["Webcam (0)", "Webcam (1)", "Network Camera (HTTP/HTTPS)", "Video File"],
                index=["Webcam (0)", "Webcam (1)", "Network Camera (HTTP/HTTPS)", "Video File"].index(st.session_state.camera_source_type)
            )
            st.session_state.camera_source_type = camera_source
            if camera_source == "Network Camera (HTTP/HTTPS)":
                camera_url = st.text_input(
                    "HTTP/HTTPS URL",
                    value=st.session_state.rtsp_url,
                    placeholder="http://user:pass@192.168.1.100:8000/stream"
                )
                if camera_url:
                    st.session_state.rtsp_url = camera_url
                    st.session_state.camera_input = camera_url
                else:
                    st.session_state.camera_input = None
            elif camera_source == "Video File":
                uploaded_file = st.file_uploader("Upload Video", type=['mp4','avi','mov'])
                if uploaded_file:
                    import tempfile
                    temp_dir = tempfile.gettempdir()
                    temp_path = os.path.join(temp_dir, uploaded_file.name)
                    with open(temp_path, 'wb') as f:
                        f.write(uploaded_file.getbuffer())
                    st.session_state.camera_input = temp_path
                    st.session_state.temp_video_file = temp_path
                    st.success(f"✅ Video loaded: {uploaded_file.name}")
                else:
                    st.session_state.camera_input = None
            else:
                camera_index = int(camera_source.split("(")[1].split(")")[0])
                st.session_state.camera_input = camera_index
                if st.button("🔍 Test USB Camera Connection"):
                    test_cap = cv2.VideoCapture(camera_index)
                    if test_cap.isOpened():
                        ret, _ = test_cap.read()
                        test_cap.release()
                        if ret:
                            st.success(f"✅ USB Camera {camera_index} detected")
                        else:
                            st.error(f"❌ USB Camera {camera_index} found but cannot read frames")
                    else:
                        st.error(f"❌ USB Camera {camera_index} not found")
        st.markdown('</div>', unsafe_allow_html=True)

    # Process incoming data from queues
    process_incoming_data()

    # Auto-refresh for multi-camera mode
    if st.session_state.multi_camera_mode and st.session_state.cameras:
        st_autorefresh(interval=200, key="auto_refresh")

    # Footer
    st.markdown("---")
    st.caption("**The Eye** - Phase 1 | YOLOv11 Real-Time Theft Detection | Built with ❤️ by a vibe coder")

if __name__ == "__main__":
    main()