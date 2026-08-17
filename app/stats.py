import sqlite3
from pathlib import Path
from datetime import datetime, timezone
import threading

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "stats.db"
_lock = threading.Lock()

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()

def record(event_type: str):
    with _lock, sqlite3.connect(DB_PATH) as conn:
        conn.execute("INSERT INTO events(event_type, created_at) VALUES (?, ?)",
                     (event_type, datetime.now(timezone.utc).isoformat()))
        conn.commit()

def count_today(event_type: str = "creature_generated") -> int:
    with _lock, sqlite3.connect(DB_PATH) as conn:
        return conn.execute("""
            SELECT COUNT(*) FROM events
            WHERE event_type=? AND date(created_at)=date('now')
        """, (event_type,)).fetchone()[0]

def summary():
    with _lock, sqlite3.connect(DB_PATH) as conn:
        total = conn.execute("SELECT COUNT(*) FROM events WHERE event_type='creature_generated'").fetchone()[0]
        today = conn.execute("""
            SELECT COUNT(*) FROM events
            WHERE event_type='creature_generated' AND date(created_at)=date('now')
        """).fetchone()[0]
    return {"creatures_today": today, "creatures_all_time": total}
