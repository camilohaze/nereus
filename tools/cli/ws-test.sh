#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"
: "${TZ:=America/Bogota}"; export TZ
echo "[ws-test] Testing WebSocket /ws/nav at API Gateway..."
PYTHON_BIN="${PYTHON_BIN:-python3}"
"$PYTHON_BIN" - <<'PY' || { echo "[ws-test] Hint: pip install websockets"; exit 1; }
import os, asyncio, sys, json
os.environ['NAV_WS_ONCE']='1'
try:
    import websockets
except Exception as e:
    print("websockets module missing:", e)
    sys.exit(2)
async def t():
    uri = "ws://localhost:8000/ws/nav"
    try:
        async with websockets.connect(uri) as ws:
            msg = await ws.recv()
            print("WS OK:", msg[:200], "...")
            try:
                json.loads(msg); print("JSON parse: OK")
            except Exception as je:
                print("JSON parse: FAIL", je); sys.exit(3)
    except Exception as e:
        print("WS connect/send failed:", e); sys.exit(4)
asyncio.run(t())
PY
echo "[ws-test] Done."
