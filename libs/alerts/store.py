from __future__ import annotations

from typing import Optional, Dict
from dataclasses import dataclass
import json
from pathlib import Path

try:
    import redis  # type: ignore
except Exception:
    redis = None

@dataclass
class AlertRecord:
    last_sent_ts: int

class AlertStore:
    def get(self, key: str) -> Optional[AlertRecord]:
        raise NotImplementedError
    def set(self, key: str, rec: AlertRecord, ttl_s: int) -> None:
        raise NotImplementedError

class RedisStore(AlertStore):
    def __init__(self, url: str):
        if redis is None:
            raise RuntimeError("redis-py no instalado")
        self.r = redis.Redis.from_url(url, decode_responses=True)

    def get(self, key: str) -> Optional[AlertRecord]:
        v = self.r.get(f"alerts:{key}")
        if not v:
            return None
        try:
            return AlertRecord(last_sent_ts=int(v))
        except Exception:
            return None

    def set(self, key: str, rec: AlertRecord, ttl_s: int) -> None:
        self.r.setex(f"alerts:{key}", ttl_s, str(rec.last_sent_ts))

class JsonlStore(AlertStore):
    def __init__(self, dir_path: str = "/data/alerts"):
        self.p = Path(dir_path).resolve()
        self.p.mkdir(parents=True, exist_ok=True)
        self.file = self.p / "store.jsonl"
        self._cache: Dict[str, AlertRecord] = {}
        self._load()

    def _load(self):
        if not self.file.exists():
            return
        try:
            with self.file.open("r", encoding="utf-8") as f:
                for line in f:
                    try:
                        obj = json.loads(line)
                        self._cache[obj["key"]] = AlertRecord(last_sent_ts=int(obj["last_sent_ts"]))
                    except Exception:
                        continue
        except Exception:
            pass

    def _append(self, key: str, rec: AlertRecord):
        with self.file.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"key": key, "last_sent_ts": rec.last_sent_ts}, ensure_ascii=False) + "\n")

    def get(self, key: str) -> Optional[AlertRecord]:
        return self._cache.get(key)

    def set(self, key: str, rec: AlertRecord, ttl_s: int) -> None:
        self._cache[key] = rec
        self._append(key, rec)
