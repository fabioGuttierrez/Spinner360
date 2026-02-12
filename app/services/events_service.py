from app.core.db import get_connection
from app.models.schemas import EventCreate, EventItem


def list_events() -> list[EventItem]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, name, duration_seconds, fps, quality, preset, boomerang,
                   delay_seconds, normal_seconds, slow_seconds, countdown_seconds,
                   frame_x, frame_y, frame_path, music_path
            FROM events
            ORDER BY id
            """
        ).fetchall()
    return [EventItem(**dict(row)) for row in rows]


def get_latest_event() -> EventItem | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, name, duration_seconds, fps, quality, preset, boomerang,
                   delay_seconds, normal_seconds, slow_seconds, countdown_seconds,
                   frame_x, frame_y, frame_path, music_path
            FROM events
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()
    return EventItem(**dict(row)) if row else None


def get_active_event_id() -> int | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT value FROM configs WHERE key = ?",
            ("active_event_id",),
        ).fetchone()
    if row is None:
        return None
    try:
        return int(row["value"])
    except (TypeError, ValueError):
        return None


def set_active_event_id(event_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO configs (key, value) VALUES (?, ?)",
            ("active_event_id", str(event_id)),
        )
        conn.commit()


def get_active_event() -> EventItem | None:
    event_id = get_active_event_id()
    if event_id is None:
        return None
    return get_event(event_id)


def get_event(event_id: int) -> EventItem | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, name, duration_seconds, fps, quality, preset, boomerang,
                   delay_seconds, normal_seconds, slow_seconds, countdown_seconds,
                   frame_x, frame_y, frame_path, music_path
            FROM events WHERE id = ?
            """,
            (event_id,),
        ).fetchone()
    return EventItem(**dict(row)) if row else None


def create_event(payload: EventCreate) -> EventItem:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO events (
                name, duration_seconds, fps, quality, preset, boomerang,
                delay_seconds, normal_seconds, slow_seconds, countdown_seconds,
                frame_x, frame_y
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.name,
                payload.duration_seconds,
                payload.fps,
                payload.quality,
                payload.preset,
                1 if payload.boomerang else 0,
                payload.delay_seconds,
                payload.normal_seconds,
                payload.slow_seconds,
                payload.countdown_seconds,
                payload.frame_x,
                payload.frame_y,
            ),
        )
        conn.commit()
        event_id = cursor.lastrowid
    return EventItem(
        id=event_id,
        name=payload.name,
        duration_seconds=payload.duration_seconds,
        fps=payload.fps,
        quality=payload.quality,
        preset=payload.preset,
        boomerang=payload.boomerang,
        delay_seconds=payload.delay_seconds,
        normal_seconds=payload.normal_seconds,
        slow_seconds=payload.slow_seconds,
        countdown_seconds=payload.countdown_seconds,
        frame_x=payload.frame_x,
        frame_y=payload.frame_y,
    )


def update_event(event_id: int, payload: EventCreate) -> EventItem | None:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE events
            SET name = ?, duration_seconds = ?, fps = ?, quality = ?, preset = ?, boomerang = ?,
                delay_seconds = ?, normal_seconds = ?, slow_seconds = ?, countdown_seconds = ?,
                frame_x = ?, frame_y = ?
            WHERE id = ?
            """,
            (
                payload.name,
                payload.duration_seconds,
                payload.fps,
                payload.quality,
                payload.preset,
                1 if payload.boomerang else 0,
                payload.delay_seconds,
                payload.normal_seconds,
                payload.slow_seconds,
                payload.countdown_seconds,
                payload.frame_x,
                payload.frame_y,
                event_id,
            ),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return None
        row = conn.execute(
            """
            SELECT id, name, duration_seconds, fps, quality, preset, boomerang,
                   delay_seconds, normal_seconds, slow_seconds, countdown_seconds,
                   frame_x, frame_y, frame_path, music_path
            FROM events WHERE id = ?
            """,
            (event_id,),
        ).fetchone()
    return EventItem(**dict(row)) if row else None


def attach_assets(event_id: int, frame_path: str | None, music_path: str | None) -> EventItem | None:
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE events SET frame_path = ?, music_path = ? WHERE id = ?",
            (frame_path, music_path, event_id),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return None
        row = conn.execute(
            """
            SELECT id, name, duration_seconds, fps, quality, preset, boomerang,
                   delay_seconds, normal_seconds, slow_seconds, countdown_seconds,
                   frame_x, frame_y, frame_path, music_path
            FROM events WHERE id = ?
            """,
            (event_id,),
        ).fetchone()
    return EventItem(**dict(row)) if row else None


def delete_event(event_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
        conn.commit()
        return cursor.rowcount > 0
