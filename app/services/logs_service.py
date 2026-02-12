import json
from datetime import datetime, timezone

from app.core.db import get_connection


def add_log(level: str, service: str, message: str, metadata: dict | None = None) -> None:
    timestamp = datetime.now(timezone.utc).isoformat()
    metadata_json = json.dumps(metadata or {})
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO logs (timestamp, level, service, message, metadata) VALUES (?, ?, ?, ?, ?)",
            (timestamp, level, service, message, metadata_json),
        )
        conn.commit()


def read_logs(limit: int = 100) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT timestamp, level, service, message, metadata
            FROM logs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]
