from fastapi import APIRouter, HTTPException

from app.models.schemas import WifiConnectRequest, WifiConnectResult, WifiScanResult
from app.services.wifi_service import connect_wifi, scan_wifi

router = APIRouter(prefix="/wifi")


@router.post("/connect", response_model=WifiConnectResult)
def wifi_connect(payload: WifiConnectRequest) -> WifiConnectResult:
    result = connect_wifi(payload)
    if not result.ok:
        raise HTTPException(status_code=400, detail=result.message)
    return result


@router.get("/scan", response_model=WifiScanResult)
def wifi_scan() -> WifiScanResult:
    return scan_wifi()
