"""
Database Utility Module for THE EYE
Provides SQLite database operations for cameras, detections, and more.
"""

import sqlite3
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import os

DB_NAME = "eye.db"


def get_connection() -> sqlite3.Connection:
    """Get a database connection."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# ==================== CAMERA OPERATIONS ====================

def get_all_cameras() -> List[Dict[str, Any]]:
    """Get all cameras from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cameras ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_camera_by_id(camera_id: int) -> Optional[Dict[str, Any]]:
    """Get a specific camera by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cameras WHERE id = ?", (camera_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def add_camera(location: str, stream_url: str = None, sensitivity: int = 5, notes: str = None) -> int:
    """Add a new camera to the database. Returns the camera ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO cameras (location, stream_url, sensitivity, notes) VALUES (?, ?, ?, ?)",
        (location, stream_url, sensitivity, notes)
    )
    camera_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return camera_id


def update_camera(camera_id: int, location: str = None, stream_url: str = None, 
                  sensitivity: int = None, notes: str = None) -> bool:
    """Update an existing camera."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Build update query dynamically
    updates = []
    params = []
    
    if location is not None:
        updates.append("location = ?")
        params.append(location)
    if stream_url is not None:
        updates.append("stream_url = ?")
        params.append(stream_url)
    if sensitivity is not None:
        updates.append("sensitivity = ?")
        params.append(sensitivity)
    if notes is not None:
        updates.append("notes = ?")
        params.append(notes)
    
    if not updates:
        return False
    
    params.append(camera_id)
    query = f"UPDATE cameras SET {', '.join(updates)} WHERE id = ?"
    cursor.execute(query, params)
    
    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def delete_camera(camera_id: int) -> bool:
    """Delete a camera from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cameras WHERE id = ?", (camera_id,))
    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def get_camera_count() -> int:
    """Get total number of cameras."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM cameras")
    count = cursor.fetchone()[0]
    conn.close()
    return count


# ==================== DETECTION OPERATIONS ====================

def add_detection(camera_id: int, detection_type: str, confidence: float = None,
                  video_path: str = None, image_path: str = None, notes: str = None) -> int:
    """Add a new detection to the database. Returns the detection ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO detections (camera_id, detection_type, confidence, video_path, image_path, notes) 
           VALUES (?, ?, ?, ?, ?, ?)""",
        (camera_id, detection_type, confidence, video_path, image_path, notes)
    )
    detection_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return detection_id


def get_all_detections(limit: int = 100) -> List[Dict[str, Any]]:
    """Get all detections from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM detections ORDER BY timestamp DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_detections_by_camera(camera_id: int, limit: int = 100) -> List[Dict[str, Any]]:
    """Get detections for a specific camera."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM detections WHERE camera_id = ? ORDER BY timestamp DESC LIMIT ?",
        (camera_id, limit)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_detection_count(start_date: datetime = None, end_date: datetime = None,
                        camera_id: int = None, detection_type: str = None) -> int:
    """Get total detection count with optional filters."""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT COUNT(*) FROM detections WHERE 1=1"
    params = []
    
    if start_date:
        query += " AND timestamp >= ?"
        params.append(start_date.isoformat())
    if end_date:
        query += " AND timestamp <= ?"
        params.append(end_date.isoformat())
    if camera_id:
        query += " AND camera_id = ?"
        params.append(camera_id)
    if detection_type:
        query += " AND detection_type = ?"
        params.append(detection_type)
    
    cursor.execute(query, params)
    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_detection_stats(days: int = 7) -> Dict[str, Any]:
    """Get detection statistics for the last N days."""
    conn = get_connection()
    cursor = conn.cursor()
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Total detections
    cursor.execute(
        "SELECT COUNT(*) FROM detections WHERE timestamp >= ?",
        (start_date.isoformat(),)
    )
    total = cursor.fetchone()[0]
    
    # Detections by type
    cursor.execute(
        """SELECT detection_type, COUNT(*) as count 
           FROM detections 
           WHERE timestamp >= ? 
           GROUP BY detection_type""",
        (start_date.isoformat(),)
    )
    by_type = {row[0]: row[1] for row in cursor.fetchall()}
    
    # Detections by camera
    cursor.execute(
        """SELECT camera_id, COUNT(*) as count 
           FROM detections 
           WHERE timestamp >= ? 
           GROUP BY camera_id""",
        (start_date.isoformat(),)
    )
    by_camera = {row[0]: row[1] for row in cursor.fetchall()}
    
    # Today's detections
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    cursor.execute(
        "SELECT COUNT(*) FROM detections WHERE timestamp >= ?",
        (today.isoformat(),)
    )
    today_count = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        "total": total,
        "by_type": by_type,
        "by_camera": by_camera,
        "today": today_count,
        "period_days": days
    }


# ==================== ALERT OPERATIONS ====================

def add_alert(camera_id: int, alert_type: str, video_path: str = None, notes: str = None) -> int:
    """Add a new alert to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO alerts (camera_id, alert_type, video_path, notes) VALUES (?, ?, ?, ?)",
        (camera_id, alert_type, video_path, notes)
    )
    alert_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return alert_id


def get_all_alerts(limit: int = 100) -> List[Dict[str, Any]]:
    """Get all alerts from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alerts ORDER BY timestamp DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_alert_count() -> int:
    """Get total alert count."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM alerts")
    count = cursor.fetchone()[0]
    conn.close()
    return count


# ==================== DASHBOARD DATA ====================

def get_dashboard_stats() -> Dict[str, Any]:
    """Get comprehensive statistics for the dashboard."""
    return {
        "cameras": get_camera_count(),
        "total_detections": get_detection_count(),
        "alerts": get_alert_count(),
        "detection_stats": get_detection_stats(7)
    }


def initialize_database():
    """Initialize the database if it doesn't exist."""
    if not os.path.exists(DB_NAME):
        from init_database import create_database
        create_database()


# ==================== PRODUCT OPERATIONS ====================

def get_all_products() -> List[Dict[str, Any]]:
    """Get all products from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_product_by_id(product_id: int) -> Optional[Dict[str, Any]]:
    """Get a specific product by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def add_product(name: str, barcode: str = None, category: str = None, image_path: str = None) -> int:
    """Add a new product to the database. Returns the product ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO products (name, barcode, category, image_path) VALUES (?, ?, ?, ?)",
        (name, barcode, category, image_path)
    )
    product_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return product_id


def update_product(product_id: int, name: str = None, barcode: str = None, 
                  category: str = None, image_path: str = None) -> bool:
    """Update an existing product."""
    conn = get_connection()
    cursor = conn.cursor()
    
    updates = []
    params = []
    
    if name is not None:
        updates.append("name = ?")
        params.append(name)
    if barcode is not None:
        updates.append("barcode = ?")
        params.append(barcode)
    if category is not None:
        updates.append("category = ?")
        params.append(category)
    if image_path is not None:
        updates.append("image_path = ?")
        params.append(image_path)
    
    if not updates:
        return False
    
    params.append(product_id)
    query = f"UPDATE products SET {', '.join(updates)} WHERE id = ?"
    cursor.execute(query, params)
    
    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def delete_product(product_id: int) -> bool:
    """Delete a product from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def get_product_count() -> int:
    """Get total number of products."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM products")
    count = cursor.fetchone()[0]
    conn.close()
    return count


if __name__ == "__main__":
    # Test the database utilities
    initialize_database()
    print("Database utilities loaded successfully!")
    
    # Test camera operations
    cameras = get_all_cameras()
    print(f"Total cameras: {len(cameras)}")
    
    # Test detection stats
    stats = get_detection_stats(7)
    print(f"Detection stats (7 days): {stats}")
