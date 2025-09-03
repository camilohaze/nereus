
from fastapi import APIRouter, Body
from libs.comms.dtn.ca_store import CAStore
from libs.logging.metrics import set_gauge
router = APIRouter(prefix="/telem", tags=["dtn"])
_store = CAStore(ttl_s=3*86400)
@router.post("/dtn_send")
def dtn_send(body: dict = Body(...)):
    payload_hex = body.get("payload_hex", "")
    try: payload = bytes.fromhex(payload_hex)
    except Exception: return {"ok": False, "error": "bad hex"}
    dup = _store.seen(payload); set_gauge('dtn_dedupe_hit', 1.0 if dup else 0.0)
    return {"ok": True, "duplicate": bool(dup), "bytes": len(payload)}
