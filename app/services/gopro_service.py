import hashlib
import os
import shutil
import subprocess

import httpx

from app.core.config import get_settings
from app.hardware.gopro.fallback import FallbackAdapter
from app.hardware.gopro.hero11 import Hero11Adapter
from app.models.schemas import (
    GoproConnectRequest,
    GoproOperationResult,
    GoproScanResult,
    GoproStatus,
    MediaStatus,
)
from app.services.events_service import get_active_event, get_event, get_latest_event
from app.services.logs_service import add_log


def _get_adapter() -> Hero11Adapter | FallbackAdapter:
    settings = get_settings()
    if settings.gopro_base_url:
        return Hero11Adapter(settings.gopro_base_url)
    return FallbackAdapter()


_media_state = MediaStatus(status="idle", message="aguardando", file_path=None)


def _set_media_state(status: str, message: str, file_path: str | None = None) -> None:
    global _media_state
    _media_state = MediaStatus(status=status, message=message, file_path=file_path)


def get_media_state() -> MediaStatus:
    return _media_state


def _select_latest_media(media_json: dict) -> tuple[str, str] | None:
    media_list = media_json.get("media") or []
    candidates: list[tuple[int, str, str]] = []
    for media in media_list:
        dir_name = media.get("d")
        files = media.get("fs") or []
        for item in files:
            name = item.get("n")
            mod_raw = item.get("mod") or item.get("modification") or "0"
            try:
                mod = int(mod_raw)
            except (TypeError, ValueError):
                mod = 0
            if dir_name and name:
                candidates.append((mod, dir_name, name))
    if not candidates:
        return None
    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[0][1], candidates[0][2]


def _download_file(url: str, target_path: str) -> tuple[bool, int | None]:
    try:
        with httpx.stream("GET", url, timeout=20.0) as response:
            if response.status_code != 200:
                return False, None
            expected = response.headers.get("Content-Length")
            expected_size = int(expected) if expected and expected.isdigit() else None
            with open(target_path, "wb") as handle:
                for chunk in response.iter_bytes():
                    handle.write(chunk)
        return True, expected_size
    except httpx.RequestError:
        return False, None


def _resolve_ffmpeg_path() -> str | None:
    settings = get_settings()
    if settings.ffmpeg_path:
        exists = os.path.exists(settings.ffmpeg_path)
        add_log(
            "info",
            "media",
            "ffmpeg_check",
            {"path": settings.ffmpeg_path, "exists": exists},
        )
        if exists:
            return settings.ffmpeg_path
    fallback = shutil.which("ffmpeg")
    add_log(
        "info",
        "media",
        "ffmpeg_check",
        {"path": fallback, "exists": bool(fallback)},
    )
    return fallback


def _run_ffmpeg(cmd: list[str]) -> tuple[bool, str]:
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        ok = result.returncode == 0
        details = result.stderr.strip() or result.stdout.strip()
        return ok, details
    except OSError:
        return False, "ffmpeg_not_found"


def _probe_has_video(ffmpeg_path: str, output_path: str) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            [ffmpeg_path, "-hide_banner", "-i", output_path],
            capture_output=True,
            text=True,
            check=False,
        )
        details = result.stderr.strip() or result.stdout.strip()
        return "Video:" in details, details
    except OSError:
        return False, "ffmpeg_not_found"


def _process_video(
    raw_path: str,
    output_path: str,
    frame_path: str | None,
    music_path: str | None,
    fps: int,
    quality: str,
    frame_x: int,
    frame_y: int,
) -> tuple[bool, str]:
    ffmpeg_path = _resolve_ffmpeg_path()
    if not ffmpeg_path:
        return False, "ffmpeg_not_found"
    base_cmd = [ffmpeg_path, "-y", "-i", raw_path]

    filter_complex = None
    cmd = list(base_cmd)
    fps_value = max(1, min(fps, 60))
    quality_key = (quality or "1080").lower()
    if quality_key in {"720", "hd"}:
        target_w, target_h = 720, 1280
    elif quality_key in {"4k", "2160"}:
        target_w, target_h = 2160, 3840
    else:
        target_w, target_h = 1080, 1920
    if frame_path:
        cmd.extend(["-i", frame_path])
        filter_complex = (
            f"[0:v]scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,"
            f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2,setsar=1[base];"
            f"[1:v]format=rgba,scale={target_w}:{target_h}[frame];"
            f"[base][frame]overlay={frame_x}:{frame_y}:format=auto,fps={fps_value}[vout]"
        )
    if music_path:
        cmd.extend(["-i", music_path])

    if not filter_complex:
        filter_complex = (
            f"[0:v]scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,"
            f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps_value}[vout]"
        )
    cmd.extend(["-filter_complex", filter_complex])

    video_map = "[vout]"

    if music_path:
        cmd.extend(["-map", video_map, "-map", f"{2 if frame_path else 1}:a", "-shortest"])
    else:
        cmd.extend(["-map", video_map, "-map", "0:a?", "-shortest"])

    encoders = [
        "libx264",
        "h264_mf",
        "h264_amf",
        "h264_nvenc",
        "h264_qsv",
        "mpeg4",
    ]
    last_details = "encoder_not_found"
    for encoder in encoders:
        attempt_cmd = list(cmd)
        attempt_cmd.extend(
            [
                "-r",
                str(fps_value),
                "-video_track_timescale",
                str(fps_value * 1000),
                "-c:v",
                encoder,
                "-pix_fmt",
                "yuv420p",
                output_path,
            ]
        )
        ok, details = _run_ffmpeg(attempt_cmd)
        if ok:
            has_video, probe_details = _probe_has_video(ffmpeg_path, output_path)
            if has_video:
                return True, details
            last_details = probe_details or "video_stream_missing"
            try:
                os.remove(output_path)
            except OSError:
                pass
        last_details = details or last_details
        try:
            os.remove(output_path)
        except OSError:
            pass
    return False, last_details


def _checksum(path: str) -> str:
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _download_with_retries(urls: list[str], target_path: str, attempts: int = 3) -> bool:
    temp_path = f"{target_path}.part"
    for attempt in range(1, attempts + 1):
        for url in urls:
            ok, expected_size = _download_file(url, temp_path)
            if not ok:
                continue
            if expected_size is not None:
                actual_size = os.path.getsize(temp_path)
                if actual_size != expected_size:
                    continue
            os.replace(temp_path, target_path)
            add_log("info", "media", "download_ok", {"file": target_path, "attempt": attempt})
            return True
        _set_media_state("downloading", f"tentativa {attempt + 1} de {attempts}")
    return False


def download_last_video() -> MediaStatus:
    settings = get_settings()
    _set_media_state("downloading", "baixando ultimo video")
    try:
        response = httpx.get(f"{settings.gopro_base_url}/gopro/media/list", timeout=5.0)
        if response.status_code != 200:
            _set_media_state("error", "falha ao listar midia")
            return _media_state
        media_json = response.json()
    except (httpx.RequestError, ValueError):
        _set_media_state("error", "falha ao acessar lista de midia")
        return _media_state

    latest = _select_latest_media(media_json)
    if latest is None:
        _set_media_state("error", "nenhum video encontrado")
        return _media_state

    dir_name, file_name = latest
    event = get_active_event() or get_latest_event()
    event_id = str(event.id) if event else "default"
    raw_dir = os.path.join(settings.videos_root, event_id, "raw")
    processed_dir = os.path.join(settings.videos_root, event_id, "processed")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)
    target_path = os.path.join(raw_dir, file_name)

    url_primary = f"{settings.gopro_base_url}/videos/DCIM/{dir_name}/{file_name}"
    url_fallback = f"{settings.gopro_base_url}/gopro/media/file/{dir_name}/{file_name}"

    download_ok = _download_with_retries([url_primary, url_fallback], target_path, attempts=3)
    if not download_ok:
        _set_media_state("error", "download falhou")
        return _media_state

    _set_media_state("processing", "aplicando moldura e musica")
    output_path = os.path.join(processed_dir, file_name)
    frame_path = event.frame_path if event else None
    music_path = event.music_path if event else None
    fps = event.fps if event else 30
    quality = event.quality if event else "1080"
    frame_x = event.frame_x if event else 0
    frame_y = event.frame_y if event else 0
    processed, details = _process_video(
        target_path,
        output_path,
        frame_path,
        music_path,
        fps,
        quality,
        frame_x,
        frame_y,
    )
    if not processed:
        _set_media_state("error", "processamento falhou", target_path)
        add_log(
            "error",
            "media",
            "process_failed",
            {"file": target_path, "ffmpeg": details},
        )
        return _media_state

    _set_media_state("success", "video processado", output_path)
    add_log("info", "media", "processed", {"file": output_path, "sha256": _checksum(output_path)})
    return _media_state


def reprocess_video(event_id: int, name: str) -> tuple[bool, str]:
    settings = get_settings()
    event = get_event(event_id)
    if event is None:
        return False, "event_not_found"
    raw_path = os.path.join(settings.videos_root, str(event_id), "raw", name)
    if not os.path.isfile(raw_path):
        return False, "raw_not_found"
    processed_dir = os.path.join(settings.videos_root, str(event_id), "processed")
    os.makedirs(processed_dir, exist_ok=True)
    output_path = os.path.join(processed_dir, name)
    processed, details = _process_video(
        raw_path,
        output_path,
        event.frame_path,
        event.music_path,
        event.fps,
        event.quality,
        event.frame_x,
        event.frame_y,
    )
    if not processed:
        add_log(
            "error",
            "media",
            "reprocess_failed",
            {"file": raw_path, "ffmpeg": details},
        )
        return False, details
    add_log(
        "info",
        "media",
        "reprocessed",
        {"file": output_path, "sha256": _checksum(output_path)},
    )
    return True, "ok"


def scan_gopro() -> GoproScanResult:
    result = _get_adapter().scan()
    add_log("info", "gopro", "scan", {"ok": result.ok, "devices": result.devices})
    return result


def connect_gopro(payload: GoproConnectRequest) -> GoproOperationResult:
    result = _get_adapter().connect(payload)
    add_log("info", "gopro", "connect", {"ok": result.ok, "message": result.message})
    return result


def get_gopro_status() -> GoproStatus:
    status = _get_adapter().status()
    return status


def start_record() -> GoproOperationResult:
    result = _get_adapter().start_record()
    add_log("info", "gopro", "record_start", {"ok": result.ok, "message": result.message})
    return result


def stop_record() -> GoproOperationResult:
    result = _get_adapter().stop_record()
    add_log("info", "gopro", "record_stop", {"ok": result.ok, "message": result.message})
    if result.ok:
        download_last_video()
    return result
