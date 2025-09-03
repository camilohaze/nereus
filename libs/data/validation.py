from __future__ import annotations

from typing import Iterable, Any
import hashlib, json

def ensure_epoch_ms(v: int) -> int:
    if not isinstance(v, int) or v < 0 or v > 10_000_000_000_000:
        raise ValueError("invalid epoch ms")
    return v

def ensure_lat(v: float) -> float:
    if not isinstance(v, (int,float)) or v < -90 or v > 90:
        raise ValueError("invalid latitude")
    return float(v)

def ensure_lon(v: float) -> float:
    if not isinstance(v, (int,float)) or v < -180 or v > 180:
        raise ValueError("invalid longitude")
    return float(v)

def non_empty(xs: Iterable[Any]) -> None:
    if xs is None or len(list(xs)) == 0:
        raise ValueError("list must not be empty")

def compute_schema_hash(obj: Any) -> str:
    try:
        s = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str)
    except Exception:
        s = str(obj)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()
