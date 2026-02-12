from fastapi import APIRouter, Query

from app.services.logs_service import read_logs

router = APIRouter(prefix="/logs")


@router.get("")
def logs_list(limit: int = Query(100, ge=1, le=1000)) -> list[dict]:
    return read_logs(limit)
