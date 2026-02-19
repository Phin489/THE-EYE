"""
THE EYE - Admin Portal Web Application
A web interface for admins to view theft detection data and live camera feeds
Run: python admin_portal.py
"""
from flask import Flask, render_template, request, redirect, url_for, session, flash, Response, jsonify
import sqlite3
import hashlib
import os
import cv2
import numpy as np
import threading
import time
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'the_eye_secret_key_change_in_production'

DB_NAME = "eye.db"

# Global camera objects for streaming
camera_instances = {}
camera_locks = {}

def get_db_connection():
    """Get database connection."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    """Hash password using SHA256."""
    return hashlib.sha256(password.encode()).hexdigest()

# Routes
@app.route('/')
def index():
    """Home page - redirect to login or dashboard."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page."""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_password = hash_password(password)
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM admin_users WHERE username = ? AND password = ?', 
                          (username, hashed_password)).fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup/Registration page."""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('signup.html')
        
        hashed_password = hash_password(password)
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO admin_users (username, email, password, role) VALUES (?, ?, ?, ?)',
                        (username, email, hashed_password, 'admin'))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists', 'error')
        finally:
            conn.close()
    
    return render_template('signup.html')

@app.route('/dashboard')
def dashboard():
    """Main dashboard - view all database data."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # Get statistics
    cameras = conn.execute('SELECT * FROM cameras').fetchall()
    products = conn.execute('SELECT * FROM products').fetchall()
    managers = conn.execute('SELECT * FROM managers').fetchall()
    alerts = conn.execute('SELECT * FROM alerts ORDER BY timestamp DESC').fetchall()
    
    conn.close()
    
    return render_template('dashboard.html', 
                           cameras=cameras, 
                           products=products, 
                           managers=managers, 
                           alerts=alerts,
                           username=session['username'])

@app.route('/logout')
def logout():
    """Logout - clear session."""
    session.clear()
    flash('You have been logged out', 'success')
    return redirect(url_for('login'))

@app.route('/add_camera', methods=['POST'])
def add_camera():
    """Add new camera."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    location = request.form['location']
    stream_url = request.form['stream_url']
    sensitivity = request.form['sensitivity']
    notes = request.form['notes']
    
    conn = get_db_connection()
    conn.execute('INSERT INTO cameras (location, stream_url, sensitivity, notes) VALUES (?, ?, ?, ?)',
                (location, stream_url, sensitivity, notes))
    conn.commit()
    conn.close()
    
    flash('Camera added successfully', 'success')
    return redirect(url_for('dashboard'))

@app.route('/add_manager', methods=['POST'])
def add_manager():
    """Add new manager."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    name = request.form['name']
    phone = request.form['phone']
    store = request.form['store']
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO managers (name, phone, store) VALUES (?, ?, ?)',
                    (name, phone, store))
        conn.commit()
        flash('Manager added successfully', 'success')
    except sqlite3.IntegrityError:
        flash('Phone number already exists', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('dashboard'))

@app.route('/delete_camera/<int:id>')
def delete_camera(id):
    """Delete camera."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    conn.execute('DELETE FROM cameras WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Camera deleted', 'success')
    return redirect(url_for('dashboard'))

@app.route('/delete_manager/<int:id>')
def delete_manager(id):
    """Delete manager."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    conn.execute('DELETE FROM managers WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Manager deleted', 'success')
    return redirect(url_for('dashboard'))

# Live Camera Feed Routes
@app.route('/live_feeds')
def live_feeds():
    """Live camera feeds page."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cameras = conn.execute('SELECT * FROM cameras').fetchall()
    conn.close()
    
    return render_template('live_feeds.html', cameras=cameras, username=session['username'])

def generate_frames(camera_id):
    """Generate video frames for streaming."""
    cap = None
    try:
        cap = cv2.VideoCapture(int(camera_id))
        if not cap.isOpened():
            for i in range(5):
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    break
        
        while cap and cap.isOpened():
            success, frame = cap.read()
            if not success:
                break
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cv2.putText(frame, timestamp, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"Camera {camera_id}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 0), 2)
            
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    except Exception as e:
        print(f"Error in generate_frames: {e}")
    finally:
        if cap:
            cap.release()

@app.route('/video_feed/<int:camera_id>')
def video_feed(camera_id):
    """Video streaming route."""
    if 'user_id' not in session:
        return "Unauthorized", 401
    
    return Response(generate_frames(camera_id),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/detect_cameras')
def detect_cameras():
    """Detect available cameras on the system."""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    available_cameras = []
    for i in range(5):
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                available_cameras.append({
                    'id': i,
                    'name': f'Camera {i}',
                    'resolution': f'{width}x{height}'
                })
                cap.release()
        except:
            pass
    
    return jsonify(available_cameras)

# Create templates folder and templates
def create_templates():
    """Create templates directory and template files."""
    if not os.path.exists('templates'):
        os.makedirs('templates')

if __name__ == '__main__':
    create_templates()
    print("Starting THE EYE Admin Portal...")
    print("Go to http://localhost:5000 in your browser")
    app.run(debug=True, port=5000)
