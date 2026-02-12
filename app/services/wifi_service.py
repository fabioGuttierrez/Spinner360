import os
import tempfile
import subprocess

from app.models.schemas import WifiConnectRequest, WifiConnectResult, WifiScanResult
from app.services.logs_service import add_log


def _build_profile_xml(ssid: str, password: str) -> str:
    return f"""
<WLANProfile xmlns=\"http://www.microsoft.com/networking/WLAN/profile/v1\">
    <name>{ssid}</name>
    <SSIDConfig>
        <SSID>
            <name>{ssid}</name>
        </SSID>
    </SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM>
        <security>
            <authEncryption>
                <authentication>WPA2PSK</authentication>
                <encryption>AES</encryption>
                <useOneX>false</useOneX>
            </authEncryption>
            <sharedKey>
                <keyType>passPhrase</keyType>
                <protected>false</protected>
                <keyMaterial>{password}</keyMaterial>
            </sharedKey>
        </security>
    </MSM>
</WLANProfile>
""".strip()


def connect_wifi(payload: WifiConnectRequest) -> WifiConnectResult:
    if os.name != "nt":
        return WifiConnectResult(ok=False, message="wifi_connect_supported_only_on_windows")

    if not payload.ssid or not payload.password:
        return WifiConnectResult(ok=False, message="ssid_and_password_required")

    profile_xml = _build_profile_xml(payload.ssid, payload.password)
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xml", mode="w", encoding="utf-8") as handle:
            handle.write(profile_xml)
            profile_path = handle.name

        add_cmd = ["netsh", "wlan", "add", "profile", f"filename={profile_path}"]
        connect_cmd = ["netsh", "wlan", "connect", f"name={payload.ssid}"]

        add_result = subprocess.run(add_cmd, capture_output=True, text=True, check=False)
        connect_result = subprocess.run(connect_cmd, capture_output=True, text=True, check=False)

        ok = add_result.returncode == 0 and connect_result.returncode == 0
        message = "connected" if ok else "connect_failed"
        add_log(
            "info" if ok else "error",
            "wifi",
            "connect",
            {
                "ssid": payload.ssid,
                "add_stdout": add_result.stdout.strip(),
                "add_stderr": add_result.stderr.strip(),
                "connect_stdout": connect_result.stdout.strip(),
                "connect_stderr": connect_result.stderr.strip(),
            },
        )
        return WifiConnectResult(ok=ok, message=message)
    finally:
        try:
            os.remove(profile_path)
        except Exception:
            pass


def scan_wifi() -> WifiScanResult:
    if os.name != "nt":
        return WifiScanResult(ok=False, networks=[])
    cmd = ["netsh", "wlan", "show", "networks", "mode=Bssid"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return WifiScanResult(ok=False, networks=[])
    networks: list[str] = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if line.startswith("SSID "):
            parts = line.split(":", 1)
            if len(parts) == 2:
                name = parts[1].strip()
                if name and name not in networks:
                    networks.append(name)
    return WifiScanResult(ok=True, networks=networks)
