from dataclasses import dataclass
import glob
import os


@dataclass(frozen=True)
class Settings:
    env: str
    db_path: str
    gopro_base_url: str
    status_stream_interval_s: float
    videos_root: str
    assets_root: str
    ffmpeg_path: str


def get_settings() -> Settings:
    ffmpeg_env = os.getenv("FFMPEG_PATH", "").strip()
    if ffmpeg_env:
        ffmpeg_path = ffmpeg_env
    else:
        user_home = os.path.expanduser("~")
        capcut_glob = os.path.join(user_home, "AppData", "Local", "CapCut", "Apps", "*", "ffmpeg.exe")
        matches = glob.glob(capcut_glob)
        ffmpeg_path = matches[0] if matches else "ffmpeg"
    return Settings(
        env=os.getenv("APP_ENV", "dev"),
        db_path=os.getenv("DB_PATH", "data/app.db"),
        gopro_base_url=os.getenv("GOPRO_BASE_URL", "http://10.5.5.9:8080"),
        status_stream_interval_s=float(os.getenv("STATUS_STREAM_INTERVAL_S", "1.0")),
        videos_root=os.getenv("VIDEOS_ROOT", "C:/App360/videos"),
        assets_root=os.getenv("ASSETS_ROOT", "C:/App360/assets/events"),
        ffmpeg_path=ffmpeg_path,
    )
