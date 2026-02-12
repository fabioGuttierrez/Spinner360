import httpx

from app.hardware.gopro.adapter import GoProAdapter
from app.models.schemas import GoproConnectRequest, GoproOperationResult, GoproScanResult, GoproStatus


class Hero11Adapter(GoProAdapter):
    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    def _get(self, path: str) -> httpx.Response | None:
        try:
            return httpx.get(f"{self._base_url}{path}", timeout=2.0)
        except httpx.RequestError:
            return None

    def _get_json(self, path: str) -> dict | None:
        response = self._get(path)
        if response is None or response.status_code != 200:
            return None
        try:
            return response.json()
        except ValueError:
            return None

    def scan(self) -> GoproScanResult:
        status = self.status()
        devices = [status.model] if status.connected else []
        return GoproScanResult(status=status, devices=devices, ok=status.connected)

    def connect(self, payload: GoproConnectRequest) -> GoproOperationResult:
        status = self.status()
        if status.connected:
            return GoproOperationResult(ok=True, message="already_connected")
        return GoproOperationResult(ok=False, message="connect_not_supported")

    def status(self) -> GoproStatus:
        version = self._get_json("/gopro/version")
        keep_alive = self._get("/gopro/camera/keep_alive")
        connected = keep_alive is not None and keep_alive.status_code == 200 and keep_alive.text.strip() == "{}"
        model = "Hero11"
        firmware = "unknown"
        if isinstance(version, dict):
            model = version.get("model_name") or model
            firmware = version.get("version") or firmware
        return GoproStatus(connected=connected, model=model, firmware=firmware)

    def start_record(self) -> GoproOperationResult:
        response = self._get("/gopro/camera/shutter/start")
        ok = response is not None and response.status_code == 200
        return GoproOperationResult(ok=ok, message="start" if ok else "start_failed")

    def stop_record(self) -> GoproOperationResult:
        response = self._get("/gopro/camera/shutter/stop")
        ok = response is not None and response.status_code == 200
        return GoproOperationResult(ok=ok, message="stop" if ok else "stop_failed")
