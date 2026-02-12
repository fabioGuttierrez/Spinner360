import os

from fastapi import APIRouter, Form, HTTPException, UploadFile

from app.core.config import get_settings
from app.models.schemas import EventCreate, EventItem
from app.services.events_service import (
    attach_assets,
    create_event,
    delete_event,
    get_event,
    get_active_event,
    list_events,
    set_active_event_id,
    update_event,
)

router = APIRouter(prefix="/events")


@router.get("", response_model=list[EventItem])
def events_list() -> list[EventItem]:
    return list_events()


@router.get("/{event_id}", response_model=EventItem)
def events_get(event_id: int) -> EventItem:
    event = get_event(event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.get("/active", response_model=EventItem)
def events_active() -> EventItem:
    event = get_active_event()
    if event is None:
        raise HTTPException(status_code=404, detail="Active event not set")
    return event


@router.post("/active/{event_id}")
def events_set_active(event_id: int) -> dict:
    event = get_event(event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    set_active_event_id(event_id)
    return {"ok": True}


@router.post("", response_model=EventItem)
def events_create(payload: EventCreate) -> EventItem:
    return create_event(payload)


@router.post("/with-assets", response_model=EventItem)
def events_create_with_assets(
    name: str = Form(...),
    duration_seconds: int = Form(...),
    fps: int = Form(30),
    quality: str = Form("1080"),
    preset: str = Form("default"),
    boomerang: bool = Form(False),
    delay_seconds: int = Form(3),
    normal_seconds: int = Form(4),
    slow_seconds: int = Form(5),
    countdown_seconds: int = Form(3),
    frame_x: int = Form(0),
    frame_y: int = Form(0),
    frame: UploadFile | None = None,
    music: UploadFile | None = None,
) -> EventItem:
    payload = EventCreate(
        name=name,
        duration_seconds=duration_seconds,
        fps=fps,
        quality=quality,
        preset=preset,
        boomerang=boomerang,
        delay_seconds=delay_seconds,
        normal_seconds=normal_seconds,
        slow_seconds=slow_seconds,
        countdown_seconds=countdown_seconds,
        frame_x=frame_x,
        frame_y=frame_y,
    )
    event = create_event(payload)
    settings = get_settings()
    target_dir = os.path.join(settings.assets_root, str(event.id))
    os.makedirs(target_dir, exist_ok=True)

    frame_path = None
    if frame is not None:
        frame_path = os.path.join(target_dir, frame.filename)
        with open(frame_path, "wb") as handle:
            handle.write(frame.file.read())

    music_path = None
    if music is not None:
        music_path = os.path.join(target_dir, music.filename)
        with open(music_path, "wb") as handle:
            handle.write(music.file.read())

    updated = attach_assets(event.id, frame_path, music_path)
    if updated is None:
        raise HTTPException(status_code=500, detail="Failed to attach assets")
    return updated


@router.put("/{event_id}", response_model=EventItem)
def events_update(event_id: int, payload: EventCreate) -> EventItem:
    event = update_event(event_id, payload)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.post("/{event_id}/with-assets", response_model=EventItem)
def events_update_with_assets(
    event_id: int,
    name: str = Form(...),
    duration_seconds: int = Form(...),
    fps: int = Form(30),
    quality: str = Form("1080"),
    preset: str = Form("default"),
    boomerang: bool = Form(False),
    delay_seconds: int = Form(3),
    normal_seconds: int = Form(4),
    slow_seconds: int = Form(5),
    countdown_seconds: int = Form(3),
    frame_x: int = Form(0),
    frame_y: int = Form(0),
    frame: UploadFile | None = None,
    music: UploadFile | None = None,
) -> EventItem:
    existing = get_event(event_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Event not found")
    payload = EventCreate(
        name=name,
        duration_seconds=duration_seconds,
        fps=fps,
        quality=quality,
        preset=preset,
        boomerang=boomerang,
        delay_seconds=delay_seconds,
        normal_seconds=normal_seconds,
        slow_seconds=slow_seconds,
        countdown_seconds=countdown_seconds,
        frame_x=frame_x,
        frame_y=frame_y,
    )
    updated = update_event(event_id, payload)
    if updated is None:
        raise HTTPException(status_code=404, detail="Event not found")

    settings = get_settings()
    target_dir = os.path.join(settings.assets_root, str(event_id))
    os.makedirs(target_dir, exist_ok=True)

    frame_path = existing.frame_path
    if frame is not None:
        frame_path = os.path.join(target_dir, frame.filename)
        with open(frame_path, "wb") as handle:
            handle.write(frame.file.read())

    music_path = existing.music_path
    if music is not None:
        music_path = os.path.join(target_dir, music.filename)
        with open(music_path, "wb") as handle:
            handle.write(music.file.read())

    result = attach_assets(event_id, frame_path, music_path)
    if result is None:
        raise HTTPException(status_code=500, detail="Failed to attach assets")
    return result


@router.delete("/{event_id}")
def events_delete(event_id: int) -> dict:
    deleted = delete_event(event_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"ok": True}
