import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import get_settings
from app.core.db import init_db, migrate_db
from app.core.logging import configure_logging
from app.services.guest_service import resolve_guest_token

configure_logging()

app = FastAPI(title="App360 API", version="0.1.0")
app.include_router(api_router, prefix="/api")

_UI_DIR = os.path.join(os.path.dirname(__file__), "ui")
app.mount("/ui", StaticFiles(directory=_UI_DIR), name="ui")
_VIDEOS_DIR = get_settings().videos_root
app.mount("/videos", StaticFiles(directory=_VIDEOS_DIR), name="videos")


@app.get("/")
def _index() -> FileResponse:
	return FileResponse(os.path.join(_UI_DIR, "index.html"))


@app.get("/g/{token}")
def _guest_download(token: str) -> FileResponse:
	target = resolve_guest_token(token)
	if target is None:
		raise HTTPException(status_code=404, detail="Token invalid")
	filename = os.path.basename(target)
	return FileResponse(target, media_type="video/mp4", filename=filename)


@app.on_event("startup")
def _startup() -> None:
	init_db()
	migrate_db()
