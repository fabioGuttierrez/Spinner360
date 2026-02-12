from fastapi import APIRouter

from app.services.update_service import run_update

router = APIRouter(prefix="/update")


@router.post("/run")
def update_run() -> dict:
    return run_update().model_dump()
