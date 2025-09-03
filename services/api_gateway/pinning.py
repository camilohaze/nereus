
from fastapi import APIRouter, Body
from libs.security.pinning import set_pin, check_pin
router = APIRouter(prefix="/security", tags=["security"])
@router.post("/set_pin")
def api_set_pin(body: dict = Body(...)):
    return set_pin(str(body.get("role","api")), str(body.get("spki_sha256","")))
@router.post("/check_pin")
def api_check_pin(body: dict = Body(...)):
    try: spki = bytes.fromhex(body.get("spki_der_hex",""))
    except Exception: return {"ok":False,"error":"bad hex"}
    return {"ok":True,"match": check_pin(str(body.get("role","api")), spki)}
