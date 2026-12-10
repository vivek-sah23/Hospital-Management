"""Tiny cache wrapper: Redis when REDIS_URL is set, otherwise in-process with TTL."""
import json
import time
from typing import Any, Callable

from app.core.config import settings

_redis = None
if settings.redis_url:
    try:
        import redis

        _redis = redis.Redis.from_url(settings.redis_url, decode_responses=True)
        _redis.ping()
    except Exception:  # fall back to memory if Redis is not reachable
        _redis = None

_memory: dict[str, tuple[float, str]] = {}
PREFIX = "hms:"


def get(key: str) -> Any | None:
    key = PREFIX + key
    if _redis is not None:
        raw = _redis.get(key)
    else:
        item = _memory.get(key)
        raw = item[1] if item and item[0] > time.time() else None
    return json.loads(raw) if raw else None


def set(key: str, value: Any, ttl: int | None = None) -> None:
    ttl = ttl or settings.cache_ttl
    raw = json.dumps(value, default=str)
    key = PREFIX + key
    if _redis is not None:
        _redis.setex(key, ttl, raw)
    else:
        _memory[key] = (time.time() + ttl, raw)


def invalidate(*prefixes: str) -> None:
    for p in prefixes:
        full = PREFIX + p
        if _redis is not None:
            for k in _redis.scan_iter(full + "*"):
                _redis.delete(k)
        else:
            for k in [k for k in _memory if k.startswith(full)]:
                _memory.pop(k, None)


def cached(key: str, fn: Callable[[], Any], ttl: int | None = None) -> Any:
    value = get(key)
    if value is None:
        value = fn()
        set(key, value, ttl)
    return value


def backend_name() -> str:
    return "redis" if _redis is not None else "memory"
