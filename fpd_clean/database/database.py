"""
Database module - SQLite storage for prediction history
Supports per-user history via scanned_by column
"""
import sqlite3
import os
from datetime import datetime
from typing import List, Optional, Dict, Any

DB_PATH = os.path.join(os.path.dirname(__file__), "predictions.db")

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            scanned_by  TEXT DEFAULT '',
            platform    TEXT NOT NULL,
            username    TEXT,
            url         TEXT,
            followers   INTEGER DEFAULT 0,
            following   INTEGER DEFAULT 0,
            posts       INTEGER DEFAULT 0,
            prediction  TEXT NOT NULL,
            confidence  REAL NOT NULL,
            reasons     TEXT,
            model_used  TEXT DEFAULT 'RandomForest',
            timestamp   TEXT NOT NULL
        )
    """)
    # Add scanned_by column if it doesn't exist (for old databases)
    try:
        cursor.execute("ALTER TABLE prediction_history ADD COLUMN scanned_by TEXT DEFAULT ''")
    except Exception:
        pass
    conn.commit()
    conn.close()

def save_prediction(
    platform: str,
    username: str,
    url: str,
    followers: int,
    following: int,
    posts: int,
    prediction: str,
    confidence: float,
    reasons: List[str],
    model_used: str = "RandomForest",
    scanned_by: str = "",
) -> int:
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO prediction_history
        (scanned_by, platform, username, url, followers, following, posts,
         prediction, confidence, reasons, model_used, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        scanned_by, platform, username, url,
        followers, following, posts,
        prediction, confidence,
        " | ".join(reasons) if reasons else "",
        model_used,
        datetime.utcnow().isoformat()
    ))
    conn.commit()
    record_id = cursor.lastrowid
    conn.close()
    return record_id

def get_history(limit: int = 50, platform: Optional[str] = None,
                scanned_by: Optional[str] = None) -> List[Dict[str, Any]]:
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM prediction_history WHERE 1=1"
    params = []
    if platform:
        query += " AND platform=?"
        params.append(platform)
    if scanned_by:
        query += " AND scanned_by=?"
        params.append(scanned_by)
    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(limit)
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_stats(scanned_by: Optional[str] = None) -> Dict[str, Any]:
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    where = "WHERE scanned_by=?" if scanned_by else ""
    params = [scanned_by] if scanned_by else []
    cursor.execute(f"SELECT COUNT(*) as total FROM prediction_history {where}", params)
    total = cursor.fetchone()["total"]
    cursor.execute(f"SELECT COUNT(*) as fake_count FROM prediction_history {where} {'AND' if scanned_by else 'WHERE'} prediction='Fake'",
                   params)
    fake_count = cursor.fetchone()["fake_count"]
    cursor.execute(f"""
        SELECT platform, COUNT(*) as count,
               SUM(CASE WHEN prediction='Fake' THEN 1 ELSE 0 END) as fake
        FROM prediction_history {where}
        GROUP BY platform
    """, params)
    platform_stats = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return {
        "total_predictions": total,
        "fake_count": fake_count,
        "real_count": total - fake_count,
        "platform_breakdown": platform_stats,
    }

if __name__ == "__main__":
    init_db()
    print("Database initialized at:", DB_PATH)
