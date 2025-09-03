import os, asyncio, json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from prometheus_client import Counter, Gauge, REGISTRY
import httpx

router = APIRouter()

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

WS_MSGS = _safe_counter('ws_messages_sent_total','WS messages sent', ['stream'])
WS_CLIENTS = _safe_gauge('ws_clients_connected','WS clients connected', ['stream'])
COMMSD_URL = os.environ.get("COMMSD_URL", "http://commsd:9200")
COMMSD_WS  = os.environ.get("COMMSD_WS", "")  # ws://commsd:9200/ws

@router.websocket("/ws/comms")
async def comms_ws(ws: WebSocket):
    await ws.accept()
    WS_CLIENTS.labels(stream='comms').inc()
    if COMMSD_WS:
        try:
            import websockets
            async with websockets.connect(COMMSD_WS) as source:
                async for msg in source:
                    WS_MSGS.labels(stream='\1').inc()
                    await ws.send_text(msg)
            return
        except Exception:
            pass
    # Fallback: polling /v1/links
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            while True:
                try:
                    r = await client.get(f"{COMMSD_URL}/v1/links")
                    WS_MSGS.labels(stream='comms').inc()
                    await ws.send_text(r.text)
                except Exception as ie:
                    WS_MSGS.labels(stream='comms').inc()
                    await ws.send_text(json.dumps({"error": str(ie)}))
                await asyncio.sleep(1.0)
    except WebSocketDisconnect:
        WS_CLIENTS.labels(stream='comms').dec()
        return
    except Exception:
        return
