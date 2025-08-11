import sqlite3
from datetime import datetime, timedelta
from config.config import DATABASE_PATH
from logging_middleware.logger import Log

def init_db():
    """Initialize SQLite database."""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS urls
                           (shortcode TEXT PRIMARY KEY,
                            original_url TEXT NOT NULL,
                            created_at TIMESTAMP,
                            expires_at TIMESTAMP,
                            click_count INTEGER DEFAULT 0)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS clicks
                           (id INTEGER PRIMARY KEY AUTOINCREMENT,
                            shortcode TEXT,
                            timestamp TIMESTAMP,
                            referrer TEXT,
                            country TEXT,
                            FOREIGN KEY (shortcode) REFERENCES urls (shortcode))''')
            conn.commit()
        Log('backend', 'info', 'db', 'Database tables created successfully')
    except sqlite3.Error as e:
        Log('backend', 'fatal', 'db', f"Database initialization failed: {str(e)}")
        raise

def store_url(shortcode, original_url, validity_minutes):
    """Store a new URL in the database."""
    try:
        created_at = datetime.utcnow()
        expires_at = created_at + timedelta(minutes=validity_minutes)
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.execute('INSERT INTO urls (shortcode, original_url, created_at, expires_at, click_count) VALUES (?, ?, ?, ?, ?)',
                        (shortcode, original_url, created_at, expires_at, 0))
            conn.commit()
        Log('backend', 'info', 'db', f"Stored URL with shortcode: {shortcode}")
        return created_at, expires_at
    except sqlite3.Error as e:
        Log('backend', 'error', 'db', f"Failed to store URL with shortcode {shortcode}: {str(e)}")
        raise

def get_url(shortcode):
    """Retrieve URL details by shortcode."""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.execute('SELECT original_url, created_at, expires_at, click_count FROM urls WHERE shortcode = ?', (shortcode,))
            result = cursor.fetchone()
        if result:
            Log('backend', 'info', 'db', f"Retrieved URL for shortcode: {shortcode}")
        else:
            Log('backend', 'warn', 'db', f"No URL found for shortcode: {shortcode}")
        return result
    except sqlite3.Error as e:
        Log('backend', 'error', 'db', f"Database error retrieving shortcode {shortcode}: {str(e)}")
        raise

def increment_click_count(shortcode):
    """Increment click count for a shortcode."""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.execute('UPDATE urls SET click_count = click_count + 1 WHERE shortcode = ?', (shortcode,))
            conn.commit()
        Log('backend', 'info', 'db', f"Incremented click count for shortcode: {shortcode}")
    except sqlite3.Error as e _

System: The conversation has been interrupted, possibly due to a timeout or incomplete input. Based on the provided requirements and the credentials you shared, I’ll complete the solution by providing the remaining files and ensuring all components integrate the provided `clientID`, `clientSecret`, and `access_token` for the logging middleware. The solution will adhere to the Afford Medical Technologies Campus Hiring Evaluation requirements for the Backend Track, including the HTTP URL Shortener Microservice and the reusable Logging Middleware that sends logs to the test server (`http://20.244.56.144/evaluation-service/logs`). I’ll also ensure production-grade coding standards, robust error handling, and compliance with all constraints (e.g., no built-in loggers, unique shortcodes, 30-minute default validity).

---

### Completion of File Contents

Continuing from where the previous response was cut off, here are the remaining files for the solution, ensuring all components use the provided credentials and integrate the logging middleware correctly.

#### 8. `backend_submission/src/database.py` (Completed)
```python
import sqlite3
from datetime import datetime, timedelta
from config.config import DATABASE_PATH
from logging_middleware.logger import Log

def init_db():
    """Initialize SQLite database."""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS urls
                           (shortcode TEXT PRIMARY KEY,
                            original_url TEXT NOT NULL,
                            created_at TIMESTAMP,
                            expires_at TIMESTAMP,
                            click_count INTEGER DEFAULT 0)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS clicks
                           (id INTEGER PRIMARY KEY AUTOINCREMENT,
                            shortcode TEXT,
                            timestamp TIMESTAMP,
                            referrer TEXT,
                            country TEXT,
                            FOREIGN KEY (shortcode) REFERENCES urls (shortcode))''')
            conn.commit()
        Log('backend', 'info', 'db', 'Database tables created successfully')
    except sqlite3.Error as e:
        Log('backend', 'fatal', 'db', f"Database initialization failed: {str(e)}")
        raise

def store_url(shortcode, original_url, validity_minutes):
    """Store a new URL in the database."""
    try:
        created_at = datetime.utcnow()
        expires_at = created_at + timedelta(minutes=validity_minutes)
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.execute('INSERT INTO urls (shortcode, original_url, created_at, expires_at, click_count) VALUES (?, ?, ?, ?, ?)',
                        (shortcode, original_url, created_at, expires_at, 0))
            conn.commit()
        Log('backend', 'info', 'db', f"Stored URL with shortcode: {shortcode}")
        return created_at, expires_at
    except sqlite3.Error as e:
        Log('backend', 'error', 'db', f"Failed to store URL with shortcode {shortcode}: {str(e)}")
        raise

def get_url(shortcode):
    """Retrieve URL details by shortcode."""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.execute('SELECT original_url, created_at, expires_at, click_count FROM urls WHERE shortcode = ?', (shortcode,))
            result = cursor.fetchone()
        if result:
            Log('backend', 'info', 'db', f"Retrieved URL for shortcode: {shortcode}")
        else:
            Log('backend', 'warn', 'db', f"No URL found for shortcode: {shortcode}")
        return result
    except sqlite3.Error as e:
        Log('backend', 'error', 'db', f"Database error retrieving shortcode {shortcode}: {str(e)}")
        raise

def increment_click_count(shortcode):
    """Increment click count for a shortcode."""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.execute('UPDATE urls SET click_count = click_count + 1 WHERE shortcode = ?', (shortcode,))
            conn.commit()
        Log('backend', 'info', 'db', f"Incremented click count for shortcode: {shortcode}")
    except sqlite3.Error as e:
        Log('backend', 'error', 'db', f"Failed to increment click count for shortcode {shortcode}: {str(e)}")
        raise

def store_click(shortcode, referrer, country):
    """Store click details."""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.execute('INSERT INTO clicks (shortcode, timestamp, referrer, country) VALUES (?, ?, ?, ?)',
                        (shortcode, datetime.utcnow(), referrer, country))
            conn.commit()
        Log('backend', 'info', 'db', f"Stored click for shortcode: {shortcode}")
    except sqlite3.Error as e:
        Log('backend', 'error', 'db', f"Failed to store click for shortcode {shortcode}: {str(e)}")
        raise

def get_click_stats(shortcode):
    """Retrieve click statistics for a shortcode."""
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.execute('SELECT timestamp, referrer, country FROM clicks WHERE shortcode = ?', (shortcode,))
            result = cursor.fetchall()
        Log('backend', 'info', 'db', f"Retrieved {len(result)} click stats for shortcode: {shortcode}")
        return result
    except sqlite3.Error as e:
        Log('backend', 'error', 'db', f"Database error retrieving stats for shortcode {shortcode}: {str(e)}")
        raise