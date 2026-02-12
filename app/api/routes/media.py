import io
import os

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel

import qrcode

from app.core.config import get_settings
from app.services.gopro_service import reprocess_video
from app.services.media_service import list_processed_videos, list_processed_video_items
from app.services.guest_service import create_guest_token


class MediaTokenRequest(BaseModel):
    event_id: int
    name: str


class MediaReprocessRequest(BaseModel):
    event_id: int
    name: str

router = APIRouter(prefix="/media")


@router.get("/list")
def media_list(event_id: int | None = Query(None, ge=1)) -> list[str]:
    return list_processed_videos(event_id)


@router.get("/items")
def media_items(event_id: int | None = Query(None, ge=1)) -> list[dict]:
    return list_processed_video_items(event_id)


@router.post("/token")
def media_token(payload: MediaTokenRequest) -> dict:
    items = list_processed_video_items(payload.event_id)
    target = next((item for item in items if item["name"] == payload.name), None)
    if target is None:
        raise HTTPException(status_code=404, detail="Video not found")
    settings = get_settings()
    file_path = os.path.join(settings.videos_root, target["path"].replace("/", os.sep))
    token = create_guest_token(file_path)
    return {"token": token, "expires_in": 600}


@router.get("/qrcode")
def media_qrcode(token: str, base: str) -> Response:
    url = f"{base.rstrip('/')}/g/{token}"
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return Response(content=buf.getvalue(), media_type="image/png")


@router.post("/reprocess")
def media_reprocess(payload: MediaReprocessRequest) -> dict:
    ok, details = reprocess_video(payload.event_id, payload.name)
    if not ok:
        raise HTTPException(status_code=400, detail=details)
    return {"ok": True}
