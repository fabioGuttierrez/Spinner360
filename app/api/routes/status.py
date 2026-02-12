import asyncio
import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.core.config import get_settings
from app.models.schemas import StatusResponse
from app.services.gopro_service import get_gopro_status, get_media_state

router = APIRouter()


@router.get("/status", response_model=StatusResponse)
def read_status() -> StatusResponse:
    return StatusResponse(
        ok=True,
        storage="unknown",
        network="unknown",
        gopro=get_gopro_status(),
        media=get_media_state(),
        version="0.1.0",
    )


@router.get("/status/stream")
async def status_stream() -> StreamingResponse:
    settings = get_settings()

    async def _event_stream():
        while True:
            payload = read_status().model_dump()
            yield f"data: {json.dumps(payload)}\n\n"
            await asyncio.sleep(settings.status_stream_interval_s)

    return StreamingResponse(_event_stream(), media_type="text/event-stream")
