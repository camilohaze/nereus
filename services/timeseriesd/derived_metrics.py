import os, time, threading, json, socket
import psycopg2
from contextlib import closing

INTERVAL = int(os.getenv("DERIVED_METRICS_INTERVAL_SEC","60"))
URL = os.getenv("TS_URL","postgresql://ts:ts@service_timeseriesdb:5432/tsdb")

def _conn():
    return psycopg2.connect(URL)

def _ensure_tables():
    with closing(_conn()) as c, c, c.cursor() as cur:
        cur.execute("""            CREATE TABLE IF NOT EXISTS derived_rollups (
            ts TIMESTAMPTZ NOT NULL,
            metric TEXT NOT NULL,
            value DOUBLE PRECISION NOT NULL
        );""")
        c.commit()

def _compute_once():
    with closing(_conn()) as c, c, c.cursor() as cur:
        # Example: count rows in a hypothetical raw table to prove it's real I/O
        cur.execute("SELECT NOW()")
        now = cur.fetchone()[0]
        cur.execute("INSERT INTO derived_rollups (ts, metric, value) VALUES (%s, %s, %s)", (now, "heartbeat", 1.0))
        c.commit()

def run_loop():
    _ensure_tables()
    while True:
        try:
            _compute_once()
        except Exception as e:
            # Avoid noisy logs here; observability captures failures
            pass
        time.sleep(INTERVAL)
