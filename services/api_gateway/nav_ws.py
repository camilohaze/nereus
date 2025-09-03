import os
import asyncio
import json
from typing import Optional

import httpx
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from prometheus_client import Counter, Gauge, REGISTRY

router = APIRouter(prefix="/ws", tags=["ws"])

# ---- Prometheus helpers (evitan duplicados en reload/multiproceso) ----
def _safe_counter(name: str, doc: str, labelnames=()):
    base = name[:-6] if name.endswith("_total") else name
    try:
        return Counter(base, doc, labelnames)
    except ValueError:
        existing = (REGISTRY._names_to_collectors.get(base)
                    or REGISTRY._names_to_collectors.get(f"{base}_total"))
        if existing is not None:
            return existing
        raise

def _safe_gauge(name: str, doc: str, labelnames=()):
    try:
        return Gauge(name, doc, labelnames)
    except ValueError:
        existing = REGISTRY._names_to_collectors.get(name)
        if existing is not None:
            return existing
        raise

WS_MSGS   = _safe_counter('ws_messages_sent', 'WS messages sent', ['stream'])
WS_ERRORS = _safe_counter('ws_messages_errors', 'WS errors', ['stream'])
WS_CLIENTS= _safe_gauge('ws_clients_connected', 'WS clients connected', ['stream'])

NAVD_URL = os.environ.get("NAVD_URL", "http://navstack:9100")
NAVD_WS  = os.environ.get("NAVD_WS", "")  # opcional: ws://navstack:9100/ws

@router.websocket("/nav")
async def nav_ws(ws: WebSocket):
    await ws.accept()
    WS_CLIENTS.labels(stream='nav').inc()
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            while True:
                try:
                    # Estado de navegación vía REST (fallback si no hay WS en navstack)
                    r = await client.get(f"{NAVD_URL}/v1/state")
                    WS_MSGS.labels(stream='nav').inc()
                    await ws.send_text(r.text)
                except Exception as ie:
                    WS_ERRORS.labels(stream='nav').inc()
                    await ws.send_text(json.dumps({"error": str(ie)}))
                await asyncio.sleep(1.0)
    except WebSocketDisconnect:
        WS_CLIENTS.labels(stream='nav').dec()
        return
    except Exception:
        WS_CLIENTS.labels(stream='nav').dec()
        return
