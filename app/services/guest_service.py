import os
import time
import uuid

from app.core.config import get_settings


_TOKENS: dict[str, tuple[str, float]] = {}


def _cleanup_expired(now: float | None = None) -> None:
    current = now or time.time()
    expired = [token for token, (_, exp) in _TOKENS.items() if exp <= current]
    for token in expired:
        _TOKENS.pop(token, None)


def create_guest_token(file_path: str, ttl_seconds: int = 600) -> str:
    now = time.time()
    _cleanup_expired(now)
    token = uuid.uuid4().hex
    _TOKENS[token] = (file_path, now + ttl_seconds)
    return token


def resolve_guest_token(token: str) -> str | None:
    _cleanup_expired()
    value = _TOKENS.get(token)
    if value is None:
        return None
    file_path, expires_at = value
    if expires_at <= time.time():
        _TOKENS.pop(token, None)
        return None
    settings = get_settings()
    root = os.path.abspath(settings.videos_root)
    target = os.path.abspath(file_path)
    if not target.startswith(root):
        return None
    if not os.path.isfile(target):
        return None
    return target
