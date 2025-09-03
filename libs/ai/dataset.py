from __future__ import annotations

from typing import List, Dict, Any, Optional
import requests
import pandas as pd
import psycopg2, psycopg2.extras

def load_timeseries_http(base_url: str, stream: str, start_ts: Optional[int]=None, end_ts: Optional[int]=None, limit:int=100000) -> pd.DataFrame:
    params = {"limit": limit, "order": "asc"}
    if start_ts is not None: params["start"] = start_ts
    if end_ts is not None: params["end"] = end_ts
    url = f"{base_url.rstrip('/')}/v1/series/{stream}"
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    items = data.get("items", data if isinstance(data, list) else [])
    rows: List[Dict[str,Any]] = []
    for it in items:
        if isinstance(it, dict):
            rows.append(it)
    df = pd.DataFrame(rows)
    if "ts" not in df.columns:
        raise ValueError("timeseries http: expected 'ts' column in items")
    df = df.sort_values("ts").reset_index(drop=True)
    return df

def load_timeseries_pg(pg_url: str, table: str, stream: str, start_ts: Optional[int]=None, end_ts: Optional[int]=None, limit:int=100000) -> pd.DataFrame:
    q = f"SELECT ts, payload FROM {table} WHERE stream=%s"
    params = [stream]
    if start_ts is not None:
        q += " AND ts >= %s"; params.append(start_ts)
    if end_ts is not None:
        q += " AND ts <= %s"; params.append(end_ts)
    q += " ORDER BY ts ASC LIMIT %s"; params.append(limit)
    rows = []
    with psycopg2.connect(pg_url) as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
            cur.execute(q, params)
            for ts, payload in cur.fetchall():
                row = {"ts": int(ts)}
                if isinstance(payload, dict):
                    row.update(payload)
                else:
                    row["payload"] = payload
                rows.append(row)
    import pandas as pd
    df = pd.DataFrame(rows).sort_values("ts").reset_index(drop=True)
    return df
