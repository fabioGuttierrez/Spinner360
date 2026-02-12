from pydantic import BaseModel


class GoproStatus(BaseModel):
    connected: bool
    model: str
    firmware: str


class GoproScanResult(BaseModel):
    ok: bool
    status: GoproStatus
    devices: list[str]


class GoproConnectRequest(BaseModel):
    ssid: str
    password: str


class GoproOperationResult(BaseModel):
    ok: bool
    message: str


class MediaStatus(BaseModel):
    status: str
    message: str
    file_path: str | None = None


class WifiConnectRequest(BaseModel):
    ssid: str
    password: str


class WifiConnectResult(BaseModel):
    ok: bool
    message: str


class WifiScanResult(BaseModel):
    ok: bool
    networks: list[str]


class StatusResponse(BaseModel):
    ok: bool
    storage: str
    network: str
    gopro: GoproStatus
    media: MediaStatus
    version: str


class EventCreate(BaseModel):
    name: str
    duration_seconds: int
    fps: int = 30
    quality: str = "1080"
    preset: str = "default"
    boomerang: bool = False
    delay_seconds: int = 3
    normal_seconds: int = 4
    slow_seconds: int = 5
    countdown_seconds: int = 3
    frame_x: int = 0
    frame_y: int = 0



class EventItem(BaseModel):
    id: int
    name: str
    duration_seconds: int
    fps: int
    quality: str
    preset: str
    boomerang: bool
    delay_seconds: int
    normal_seconds: int
    slow_seconds: int
    countdown_seconds: int
    frame_x: int
    frame_y: int
    frame_path: str | None = None
    music_path: str | None = None
