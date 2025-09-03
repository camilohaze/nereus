from __future__ import annotations

from typing import Any, Dict, Iterable, List
import os
from contextlib import contextmanager
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

def _url() -> str:
    url = os.getenv("TS_URL")
    if not url:
        raise RuntimeError("TIMESERIES_URL is required")
    # Optional SSL options
    sslmode = os.getenv("TIMESERIES_SSLMODE", "prefer")
    if "sslmode" not in url and url.startswith("postgres"):
        joiner = "&" if "?" in url else "?"
        url = f"{url}{joiner}sslmode={sslmode}"
    return url

_engine: Engine | None = None

def engine() -> Engine:
    global _engine
    if _engine is None:
        _engine = create_engine(_url(), future=True, pool_pre_ping=True, pool_size=int(os.getenv("TIMESERIES_POOL_SIZE","10")))
    return _engine

@contextmanager
def conn():
    e = engine()
    with e.begin() as c:
        yield c

def ensure_schema():
    with conn() as c:
        c.execute(text("""
        CREATE TABLE IF NOT EXISTS measurements(
            ts TIMESTAMPTZ NOT NULL,
            metric TEXT NOT NULL,
            value DOUBLE PRECISION NOT NULL,
            tags JSONB
        );
        """))
        try:
            c.execute(text("""SELECT create_hypertable('measurements','ts', if_not_exists => TRUE);"""))
        except Exception:
            pass

def ensure_indexes():
    with conn() as c:
        c.execute(text("CREATE INDEX IF NOT EXISTS measurements_metric_ts_idx ON measurements (metric, ts)"))
        try:
            c.execute(text("CREATE INDEX IF NOT EXISTS measurements_tags_idx ON measurements USING GIN (tags)"))
        except Exception:
            pass

def apply_policies():
    from os import getenv
    retention_days = int(getenv("TS_RETENTION_DAYS", "30"))
    compress_after_days = int(getenv("TS_COMPRESSION_AFTER_DAYS", "7"))
    with conn() as c:
        try:
            c.execute(text("SELECT add_retention_policy('measurements', INTERVAL :days || ' days')"), {"days": retention_days})
        except Exception:
            pass
        try:
            c.execute(text("ALTER TABLE measurements SET (timescaledb.compress, timescaledb.compress_segmentby = 'metric')"))
            c.execute(text("SELECT add_compression_policy('measurements', INTERVAL :days || ' days')"), {"days": compress_after_days})
        except Exception:
            pass

def write_points(rows: Iterable[Dict[str, Any]]):
    ensure_schema()
    with conn() as c:
        c.execute(text("""INSERT INTO measurements(ts, metric, value, tags) VALUES (:ts, :metric, :value, :tags)"""), list(rows))

def query_points(metric: str, ts_from: str, ts_to: str, limit: int = 5000) -> List[Dict[str, Any]]:
    with conn() as c:
        rs = c.execute(text("""SELECT ts, metric, value, tags FROM measurements
                              WHERE metric=:metric AND ts BETWEEN :ts_from AND :ts_to
                              ORDER BY ts ASC LIMIT :limit"""), 
                       {"metric": metric, "ts_from": ts_from, "ts_to": ts_to, "limit": limit})
        out = [{"ts": str(r.ts), "metric": r.metric, "value": float(r.value), "tags": r.tags} for r in rs]
        return out
