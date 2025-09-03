
from fastapi import APIRouter, Body, HTTPException
from libs.logging.hmac_sig import sign, verify

router = APIRouter(prefix="/hmac", tags=["security"])

@router.post("/sign")
def hmac_sign(body: dict = Body(...)):
    sig = sign(body)
    return {"signature": sig}

@router.post("/verify")
def hmac_verify(body: dict = Body(...)):
    payload = body.get('payload') or {}
    signature = body.get('signature') or ''
    if not verify(payload, signature):
        raise HTTPException(400, "firma inválida")
    return {"ok": True}
