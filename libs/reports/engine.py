from __future__ import annotations

import os, io, csv, json, gzip, hashlib
from dataclasses import dataclass
from typing import List, Optional, Dict, Any, Iterable
from pathlib import Path
from datetime import datetime
from urllib.parse import urlencode

# Modelos livianos (evitamos dependencia fuerte aquí)
@dataclass
class ReportRequest:
    name: str
    streams: Optional[List[str]] = None
    start_ts: Optional[int] = None
    end_ts: Optional[int] = None
    format: str = "csv"  # "csv" | "json"
    compress: bool = True

class ReportGenerator:
    def __init__(self, base_dir: str = "/data/reports", timeseries_url: str = ""):
        self.base = Path(base_dir).resolve()
        self.base.mkdir(parents=True, exist_ok=True)
        self.timeseries_url = timeseries_url or os.getenv("TS_URL","").strip()
        self.ts_table = os.getenv("TS_TABLE","telemetry")

    # ------------- public API -------------
    def generate(self, req: ReportRequest) -> Path:
        self._validate(req)
        streams = req.streams or self._discover_streams()
        stamp = datetime.utcnow().strftime("%Y%m%d%H%M")
        sid = hashlib.sha256(",".join(streams).encode("utf-8")).hexdigest()[:8]
        ext = "csv" if req.format == "csv" else "json"
        fname = f"{req.name}.{stamp}-{sid}.{ext}" + (".gz" if req.compress else "")
        out = self._safe_join(self.base, fname)
        # fetch & write
        if req.format == "csv":
            self._write_csv(out, streams, req.start_ts, req.end_ts, gzip_on=req.compress)
        else:
            self._write_json(out, streams, req.start_ts, req.end_ts, gzip_on=req.compress)
        return out

    def list_reports(self) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        for p in sorted(self.base.glob("*"), key=lambda x: x.stat().st_mtime, reverse=True):
            if p.is_file():
                items.append({
                    "file": p.name,
                    "size": p.stat().st_size,
                    "mtime": int(p.stat().st_mtime*1000)
                })
        return items

    # ------------- internals -------------
    def _validate(self, req: ReportRequest) -> None:
        if not req.name or "/" in req.name or ".." in req.name:
            raise ValueError("invalid report name")
        if req.streams is not None and len(req.streams) == 0:
            raise ValueError("streams must be non-empty or None")
        if req.format not in ("csv","json"):
            raise ValueError("invalid format")
        if (req.start_ts is not None and req.end_ts is not None) and req.start_ts > req.end_ts:
            raise ValueError("start_ts must be <= end_ts")

    def _safe_join(self, base: Path, name: str) -> Path:
        target = (base / name).resolve()
        if base not in target.parents and base != target:
            raise ValueError("unsafe output path")
        return target

    def _discover_streams(self) -> List[str]:
        # Estrategia simple: si hay TIMESERIES_URL HTTP, pedir /v1/streams (si existe); si no, fallback a ["telemetry"]
        url = self.timeseries_url
        if url.startswith("http://") or url.startswith("https://"):
            try:
                import requests
                r = requests.get(url.rstrip("/") + "/streams", timeout=3)
                if r.ok:
                    data = r.json()
                    if isinstance(data, dict) and "items" in data and isinstance(data["items"], list):
                        out = [str(x) for x in data["items"] if isinstance(x, (str,int))]
                        if out:
                            return out
            except Exception:
                pass
        # fallback: único stream lógico
        return ["telemetry"]

    def _query_iterator(self, stream: str, start_ts: Optional[int], end_ts: Optional[int]) -> Iterable[Dict[str, Any]]:
        url = self.timeseries_url
        if url.startswith("http://") or url.startswith("https://"):
            yield from self._iter_http(url, stream, start_ts, end_ts)
        elif url.startswith("postgres://") or url.startswith("postgresql://"):
            yield from self._iter_pg(url, stream, start_ts, end_ts)
        else:
            # Sin backend definido → vacio
            if False:
                yield {}  # pragma: no cover
            return

    def _iter_http(self, base: str, stream: str, start_ts: Optional[int], end_ts: Optional[int]) -> Iterable[Dict[str, Any]]:
        # Asumimos API estilo: GET /v1/series/{stream}?start=&end=&limit=10000&order=asc
        import requests
        qs = {}
        if start_ts is not None: qs["start"] = start_ts
        if end_ts is not None: qs["end"] = end_ts
        qs["limit"] = 100000
        qs["order"] = "asc"
        url = f"{base.rstrip('/')}/v1/series/{stream}?{urlencode(qs)}"
        try:
            r = requests.get(url, timeout=10)
            r.raise_for_status()
            data = r.json()
            # Permitimos dos formatos: {"items":[{"ts":.., ...}]} o lista directa
            items = data.get("items", data if isinstance(data, list) else [])
            for row in items:
                if isinstance(row, dict):
                    out = {"stream": stream}
                    out.update(row)
                    yield out
        except Exception:
            return

    def _iter_pg(self, pg_url: str, stream: str, start_ts: Optional[int], end_ts: Optional[int]) -> Iterable[Dict[str, Any]]:
        try:
            import psycopg2, psycopg2.extras
        except Exception:
            return
        q = f"SELECT ts, payload FROM {self.ts_table} WHERE stream=%s"
        params: List[Any] = [stream]
        if start_ts is not None:
            q += " AND ts >= %s"
            params.append(start_ts)
        if end_ts is not None:
            q += " AND ts <= %s"
            params.append(end_ts)
        q += " ORDER BY ts ASC LIMIT 100000"
        try:
            with psycopg2.connect(pg_url) as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
                    cur.execute(q, params)
                    for ts, payload in cur.fetchall():
                        row = {"stream": stream, "ts": int(ts)}
                        if isinstance(payload, dict):
                            row.update(payload)
                        else:
                            row["payload"] = payload
                        yield row
        except Exception:
            return

    def _write_csv(self, out_path: Path, streams: List[str], start_ts: Optional[int], end_ts: Optional[int], gzip_on: bool):
        tmp = io.StringIO()
        writer = None
        for s in streams:
            for row in self._query_iterator(s, start_ts, end_ts):
                if writer is None:
                    # encabezados desde la primera fila
                    cols = sorted(set(row.keys()))
                    writer = csv.DictWriter(tmp, fieldnames=cols)
                    writer.writeheader()
                writer.writerow(row)
        data = tmp.getvalue().encode("utf-8")
        if gzip_on:
            with gzip.open(out_path, "wb") as f:
                f.write(data)
        else:
            with open(out_path, "wb") as f:
                f.write(data)

    def _write_json(self, out_path: Path, streams: List[str], start_ts: Optional[int], end_ts: Optional[int], gzip_on: bool):
        items = []
        for s in streams:
            for row in self._query_iterator(s, start_ts, end_ts):
                items.append(row)
        payload = json.dumps({"items": items}, ensure_ascii=False).encode("utf-8")
        if gzip_on:
            with gzip.open(out_path, "wb") as f:
                f.write(payload)
        else:
            with open(out_path, "wb") as f:
                f.write(payload)
