import os
import sqlite3

from app.core.config import get_settings


def _ensure_db_dir(db_path: str) -> None:
    db_dir = os.path.dirname(db_path)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)


def init_db() -> None:
    settings = get_settings()
    _ensure_db_dir(settings.db_path)
    conn = sqlite3.connect(settings.db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                duration_seconds INTEGER NOT NULL,
                fps INTEGER NOT NULL DEFAULT 30,
                quality TEXT NOT NULL DEFAULT '1080',
                preset TEXT NOT NULL DEFAULT 'default',
                boomerang INTEGER NOT NULL DEFAULT 0,
                delay_seconds INTEGER NOT NULL DEFAULT 3,
                normal_seconds INTEGER NOT NULL DEFAULT 4,
                slow_seconds INTEGER NOT NULL DEFAULT 5,
                countdown_seconds INTEGER NOT NULL DEFAULT 3,
                frame_x INTEGER NOT NULL DEFAULT 0,
                frame_y INTEGER NOT NULL DEFAULT 0,
                frame_path TEXT,
                music_path TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                level TEXT NOT NULL,
                service TEXT NOT NULL,
                message TEXT NOT NULL,
                metadata TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS configs (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def _ensure_event_columns(conn: sqlite3.Connection) -> None:
    columns = {row[1] for row in conn.execute("PRAGMA table_info(events)").fetchall()}
    missing = {
        "fps": "INTEGER NOT NULL DEFAULT 30",
        "quality": "TEXT NOT NULL DEFAULT '1080'",
        "preset": "TEXT NOT NULL DEFAULT 'default'",
        "boomerang": "INTEGER NOT NULL DEFAULT 0",
        "delay_seconds": "INTEGER NOT NULL DEFAULT 3",
        "normal_seconds": "INTEGER NOT NULL DEFAULT 4",
        "slow_seconds": "INTEGER NOT NULL DEFAULT 5",
        "countdown_seconds": "INTEGER NOT NULL DEFAULT 3",
        "frame_x": "INTEGER NOT NULL DEFAULT 0",
        "frame_y": "INTEGER NOT NULL DEFAULT 0",
        "frame_path": "TEXT",
        "music_path": "TEXT",
    }
    for name, ddl in missing.items():
        if name not in columns:
            conn.execute(f"ALTER TABLE events ADD COLUMN {name} {ddl}")


def migrate_db() -> None:
    settings = get_settings()
    _ensure_db_dir(settings.db_path)
    conn = sqlite3.connect(settings.db_path)
    try:
        _ensure_event_columns(conn)
        conn.commit()
    finally:
        conn.close()


def get_connection() -> sqlite3.Connection:
    settings = get_settings()
    _ensure_db_dir(settings.db_path)
    conn = sqlite3.connect(settings.db_path)
    conn.row_factory = sqlite3.Row
    return conn
