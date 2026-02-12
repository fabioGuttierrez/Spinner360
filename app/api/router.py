from fastapi import APIRouter

from app.api.routes import events, gopro, logs, media, status, update, wifi

api_router = APIRouter()

api_router.include_router(status.router, tags=["status"])
api_router.include_router(gopro.router, tags=["gopro"])
api_router.include_router(events.router, tags=["events"])
api_router.include_router(update.router, tags=["update"])
api_router.include_router(logs.router, tags=["logs"])
api_router.include_router(wifi.router, tags=["wifi"])
api_router.include_router(media.router, tags=["media"])
