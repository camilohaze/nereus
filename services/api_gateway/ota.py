
from fastapi import APIRouter, Body
from libs.ota.ab import stage, commit, rollback, verify_image, boot_attempt, boot_success
router = APIRouter(prefix="/ota", tags=["ota"])
@router.post("/stage")
def ota_stage(body: dict = Body(...)):
    return stage(str(body.get("slot","B")), str(body.get("sha256","")))
@router.post("/commit")
def ota_commit(): return commit()
@router.post("/rollback")
def ota_rollback(): return rollback()
@router.post("/verify")
def ota_verify(body: dict = Body(...)):
    data_hex = body.get("data_hex","")
    try: data = bytes.fromhex(data_hex)
    except Exception: return {"ok":False, "error":"bad hex"}
    return {"ok": True, "valid": verify_image(data, str(body.get("sha256","")))}
@router.post("/boot_attempt")
def ota_boot_attempt(): return boot_attempt()
@router.post("/boot_success")
def ota_boot_success(): return boot_success()
