import sqlite3
import os

DB_NAME = "eye.db"

def create_database():
    """Create all tables if they don't exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Table: cameras
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cameras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT NOT NULL,
            stream_url TEXT,
            sensitivity INTEGER DEFAULT 5,
            notes TEXT
        )
    ''')

    # Table: products
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            barcode TEXT UNIQUE,
            category TEXT,
            image_path TEXT
        )
    ''')

    # Table: managers
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS managers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            store TEXT,
            active BOOLEAN DEFAULT 1
        )
    ''')

    # Table: alerts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            camera_id INTEGER,
            alert_type TEXT CHECK(alert_type IN ('concealment', 'sweethearting', 'mismatch')),
            video_path TEXT,
            manager_responded BOOLEAN DEFAULT 0,
            notes TEXT,
            FOREIGN KEY (camera_id) REFERENCES cameras(id)
        )
    ''')

    # Table: admin_users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            role TEXT DEFAULT 'admin',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Table: detections (for storing detection counts)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            camera_id INTEGER,
            detection_type TEXT CHECK(detection_type IN ('concealment', 'sweethearting', 'mismatch', 'motion')),
            confidence REAL,
            video_path TEXT,
            image_path TEXT,
            notes TEXT,
            FOREIGN KEY (camera_id) REFERENCES cameras(id)
        )
    ''')

    conn.commit()
    conn.close()
    print(f"Database '{DB_NAME}' created successfully with all tables.")

if __name__ == "__main__":
    create_database()