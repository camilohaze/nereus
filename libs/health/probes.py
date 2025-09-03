from __future__ import annotations

import os, time, socket
from dataclasses import dataclass
from typing import Optional, Tuple
from urllib.parse import urlparse

_MONO_START = time.monotonic()

def _tcp_ping(host: str, port: int, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def _parse_host_port(url: str, default_port: int) -> Optional[Tuple[str,int]]:
    try:
        u = urlparse(url)
        if u.scheme and u.hostname:
            p = u.port or default_port
            return (u.hostname, p)
        # If plain 'host:port'
        if ":" in url and "://" not in url:
            host, sp = url.split(":", 1)
            return (host.strip(), int(sp.strip()))
        if url and "://" not in url:
            # host only with default port
            return (url.strip(), default_port)
    except Exception:
        return None
    return None

@dataclass
class Heartbeat:
    _last: float = time.monotonic()

    def touch(self) -> None:
        self._last = time.monotonic()

    def age_ms(self) -> Optional[int]:
        age = (time.monotonic() - self._last) * 1000.0
        return int(age)

def get_version() -> str:
    # Prefer env VERSION; then VERSION file; optionally append GIT_COMMIT short
    ver = os.getenv("VERSION", "").strip()
    if not ver:
        try:
            with open("VERSION", "r", encoding="utf-8") as f:
                ver = f.read().strip()
        except Exception:
            ver = "0.0.0"
    commit = os.getenv("GIT_COMMIT", "").strip()
    if commit:
        commit = commit[:7]
        ver = f"{ver}+{commit}"
    return ver

def probe_timeseries(url: Optional[str] = None, timeout: float = 0.5) -> Optional[bool]:
    url = url or os.getenv("TS_URL", "").strip()
    if not url:
        return None
    hp = None
    if url.startswith("postgres://") or url.startswith("postgresql://"):
        hp = _parse_host_port(url, 5432)
    elif url.startswith("http://") or url.startswith("https://"):
        hp = _parse_host_port(url, 80 if url.startswith("http://") else 443)
    else:
        hp = _parse_host_port(url, 5432)
    if not hp:
        return False
    return _tcp_ping(hp[0], hp[1], timeout=timeout)

def probe_nats(url: Optional[str] = None, timeout: float = 0.5) -> Optional[bool]:
    url = url or os.getenv("NATS_URL", "").strip()
    if not url:
        return None
    hp = _parse_host_port(url, 4222)
    if not hp:
        return False
    return _tcp_ping(hp[0], hp[1], timeout=timeout)

def probe_mqtt(host: Optional[str] = None, port: Optional[int] = None, timeout: float = 0.5) -> Optional[bool]:
    host = host or os.getenv("MQTT_HOST", "").strip()
    if not host:
        url = os.getenv("MQTT_URL", "").strip()
        if url:
            hp = _parse_host_port(url, 1883)
            if not hp: 
                return False
            host, port = hp
    port = port or int(os.getenv("MQTT_PORT", "1883"))
    if not host:
        return None
    return _tcp_ping(host, int(port), timeout=timeout)

def probe_redis(url: Optional[str] = None, timeout: float = 0.5) -> Optional[bool]:
    url = url or os.getenv("REDIS_URL", os.getenv("CACHE_URL","")).strip()
    if not url:
        return None
    hp = _parse_host_port(url, 6379)
    if not hp:
        return False
    return _tcp_ping(hp[0], hp[1], timeout=timeout)
