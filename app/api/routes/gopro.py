from fastapi import APIRouter

from app.models.schemas import GoproConnectRequest, GoproStatus
from app.services.gopro_service import connect_gopro, download_last_video, scan_gopro, start_record, stop_record

router = APIRouter(prefix="/gopro")


@router.get("/status", response_model=GoproStatus)
def gopro_status() -> GoproStatus:
    return scan_gopro().status


@router.post("/scan")
def gopro_scan() -> dict:
    return scan_gopro().model_dump()


@router.post("/connect")
def gopro_connect(payload: GoproConnectRequest) -> dict:
    return connect_gopro(payload).model_dump()


@router.post("/record/start")
def gopro_record_start() -> dict:
    return start_record().model_dump()


@router.post("/record/stop")
def gopro_record_stop() -> dict:
    return stop_record().model_dump()


@router.post("/media/last")
def gopro_media_last() -> dict:
    return download_last_video().model_dump()
