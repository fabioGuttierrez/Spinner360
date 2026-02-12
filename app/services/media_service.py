import os

from app.core.config import get_settings
from app.services.events_service import get_active_event, get_latest_event, get_event


def _resolve_event(event_id: int | None = None):
    if event_id is not None:
        return get_event(event_id)
    return get_active_event() or get_latest_event()


def list_processed_videos(event_id: int | None = None) -> list[str]:
    settings = get_settings()
    event = _resolve_event(event_id)
    if event is None:
        return []
    processed_dir = os.path.join(settings.videos_root, str(event.id), "processed")
    if not os.path.isdir(processed_dir):
        return []
    items: list[tuple[float, str]] = []
    for name in os.listdir(processed_dir):
        if not name.lower().endswith(".mp4"):
            continue
        full_path = os.path.join(processed_dir, name)
        items.append((os.path.getmtime(full_path), name))
    items.sort(key=lambda x: x[0], reverse=True)
    return [f"{event.id}/processed/{name}" for _, name in items]


def list_processed_video_items(event_id: int | None = None) -> list[dict]:
    settings = get_settings()
    event = _resolve_event(event_id)
    if event is None:
        return []
    processed_dir = os.path.join(settings.videos_root, str(event.id), "processed")
    if not os.path.isdir(processed_dir):
        return []
    items: list[dict] = []
    for name in os.listdir(processed_dir):
        if not name.lower().endswith(".mp4"):
            continue
        full_path = os.path.join(processed_dir, name)
        stat = os.stat(full_path)
        items.append(
            {
                "event_id": event.id,
                "name": name,
                "size": stat.st_size,
                "updated_at": int(stat.st_mtime),
                "path": f"{event.id}/processed/{name}",
            }
        )
    items.sort(key=lambda x: x["updated_at"], reverse=True)
    return items
