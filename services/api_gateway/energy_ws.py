import os, asyncio, json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from prometheus_client import Counter, REGISTRY
import httpx

router = APIRouter()

WS_CLIENTS = Counter("ws_clients_total", "WebSocket clients", ["stream"])
WS_MSGS = Counter("ws_messages_total", "WebSocket messages sent", ["stream"])

ENERGYD_URL = os.environ.get("ENERGYD_URL", "http://energyd:9000")

@router.websocket("/ws/energy")
async def ws_energy(ws: WebSocket):
    await ws.accept()
    WS_CLIENTS.labels(stream="energy").inc()
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            # send an immediate snapshot
            try:
                r = await client.get(f"{ENERGYD_URL}/v1/summary")
                payload = r.json()
            except Exception as e:
                payload = {"error":"energyd unavailable", "detail": str(e)}
            await ws.send_text(json.dumps(payload))
            WS_MSGS.labels(stream="energy").inc()

            # stream updates
            while True:
                await asyncio.sleep(1.0)
                try:
                    r = await client.get(f"{ENERGYD_URL}/v1/summary")
                    payload = r.json()
                except Exception as e:
                    payload = {"error":"energyd unavailable", "detail": str(e)}
                await ws.send_text(json.dumps(payload))
                WS_MSGS.labels(stream="energy").inc()
    except WebSocketDisconnect:
        # client closed the connection
        pass
    finally:
        try:
            await ws.close()
        except Exception:
            pass
