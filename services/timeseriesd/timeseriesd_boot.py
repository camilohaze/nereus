#!/usr/bin/env python3
import os, time, socket, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading as _t
from services.timeseriesd.derived_metrics import run_loop as _derived_run

TS_URL = os.getenv("TS_URL", "postgresql://ts:ts@service_timeseriesdb:5432/tsdb")
CHECK_EVERY = int(os.getenv("TS_HEALTH_INTERVAL_SEC", "15"))
PORT = int(os.getenv("TS_METRICS_PORT", "9108"))

_up = 0
_ping_ms = -1
_last_err = ""

def _parse_pg(url: str):
    # Very simple parser, expects postgresql://user:pass@host:port/db
    assert url.startswith("postgres"), "Only PostgreSQL URLs are supported"
    body = url.split("://",1)[1]
    creds, rest = body.split("@",1)
    user, pwd = creds.split(":",1)
    hostport, db = rest.split("/",1)
    host, port = hostport.split(":",1)
    return host, int(port), db.split("?")[0], user, pwd

def _check_loop():
    global _up, _ping_ms, _last_err
    while True:
        t0 = time.time()
        try:
            host, port, db, user, pwd = _parse_pg(TS_URL)
            # TCP probe; we do not import heavy drivers here
            sock = socket.create_connection((host, port), timeout=3.0)
            sock.close()
            _up = 1
            _last_err = ""
            _ping_ms = int((time.time() - t0) * 1000)
        except Exception as e:
            _up = 0
            _last_err = str(e)[:200]
            _ping_ms = -1
        time.sleep(CHECK_EVERY)

class _Metrics(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            code = 200 if _up == 1 else 503
            self.send_response(code); self.end_headers()
            self.wfile.write(b"OK" if code==200 else b"DOWN"); return
        if self.path != "/metrics":
            self.send_response(404); self.end_headers(); return
        lines = [
            "# HELP timeseries_up 1 if timeseries is reachable (TCP)",
            "# TYPE timeseries_up gauge",
            f"timeseries_up {_up}",
            "# HELP timeseries_ping_ms Last TCP dial latency in ms (-1 if down)",
            "# TYPE timeseries_ping_ms gauge",
            f"timeseries_ping_ms {_ping_ms}",
        ]
        if _last_err:
            # As label (last error is truncated to avoid cardinality explosion)
            lines.append(f'timeseries_last_error{{msg="{_last_err}"}} 1')
        body = ("\n".join(lines) + "\n").encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type","text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    threading.Thread(target=_check_loop, daemon=True).start()
    (_t.Thread(target=_derived_run, daemon=True).start() if os.getenv("DERIVED_METRICS_ENABLE","true").lower() in ("1","true","yes","on") else None)
    HTTPServer(("0.0.0.0", PORT), _Metrics).serve_forever()
