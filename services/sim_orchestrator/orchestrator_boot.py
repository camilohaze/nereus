#!/usr/bin/env python3
import os, subprocess, signal, sys, time
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

_adapter_status = {"ros2": 0, "bridge": 0}

class _MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            self.send_response(404); self.end_headers(); return
        body = ["# HELP sim_orchestrator_adapter_up 1 if adapter running",
                "# TYPE sim_orchestrator_adapter_up gauge"]
        for k,v in _adapter_status.items():
            body.append(f'sim_orchestrator_adapter_up{{adapter="{k}"}} {int(v)}')
        payload = ("\n".join(body) + "\n").encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type","text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

def _serve_metrics():
    try:
        HTTPServer(("0.0.0.0", 9107), _MetricsHandler).serve_forever()
    except Exception as e:
        print(f"[orchestrator] metrics server error: {e}", flush=True)


ENABLE_BRIDGE = os.getenv("ORCH_ENABLE_BRIDGE", "true").lower() in ("1","true","yes","on")
ENABLE_ROS2   = os.getenv("ORCH_ENABLE_ROS2", "true").lower() in ("1","true","yes","on")
ROS2_CMD      = os.getenv("ORCH_ROS2_CMD", "ros2 daemon start")

procs = []

def spawn(cmd, name):
    print(f"[orchestrator] starting {name}: {cmd}", flush=True)
    p = subprocess.Popen(cmd, shell=True, preexec_fn=os.setsid)
    return p

def shutdown(sig, frame):
    print("[orchestrator] shutting down...", flush=True)
    for p in procs:
        try:
            os.killpg(os.getpgid(p.pid), signal.SIGTERM)
        except Exception:
            pass
    time.sleep(3)
    for p in procs:
        if p.poll() is None:
            try:
                os.killpg(os.getpgid(p.pid), signal.SIGKILL)
            except Exception:
                pass
    sys.exit(0)

signal.signal(signal.SIGINT, shutdown)
signal.signal(signal.SIGTERM, shutdown)

if ENABLE_BRIDGE:
    # Start rosbridge websocket on default 9090 (no host port mapping in compose)
    procs.append(spawn("ros2 run rosbridge_server rosbridge_websocket", "rosbridge"))

if ENABLE_ROS2 and ROS2_CMD.strip():
    procs.append(spawn(ROS2_CMD, "ros2"))
    _adapter_status["ros2"] = 1

threading.Thread(target=_serve_metrics, daemon=True).start()

if not procs:
    print("[orchestrator] WARNING: no adapters enabled; sleeping to keep container alive", flush=True)
    while True:
        time.sleep(3600)

# Wait for any to exit; if one dies, we shutdown everything
while True:
    for p in list(procs):
        ret = p.poll()
        if ret is not None:
            print(f"[orchestrator] process exited with code {ret}; stopping all", flush=True)
            shutdown(None, None)
    time.sleep(1)
