import os, hmac, hashlib, json
from fastapi import APIRouter, Body, Header, HTTPException
from libs.logging.metrics import Counter
from libs.planning.policy import save_policy
from libs.planning.alerts_logic import decide_policy

router = APIRouter(prefix="/alerts", tags=["alerts-hook"])
ALERTS_HTTP = Counter("alerts_msgs_total", "Alerts messages", ["src"])

def _verify_signature(body_bytes: bytes, signature_256: str | None, signature_raw: str | None) -> bool:
    secret = os.environ.get("ALERTS_HOOK_SECRET", "")
    if not secret:
        # No secret configured: accept (use network ACLs in production)
        return True
    if not signature_256 and not signature_raw:
        return False
    digest = hmac.new(secret.encode("utf-8"), body_bytes, hashlib.sha256).hexdigest()
    expected_prefixed = f"sha256={digest}"
    return signature_256 == expected_prefixed or signature_raw == digest


@router.post("/hook")
def hook(body: dict = Body(...), x_hub_signature_256: str | None = Header(default=None), x_signature: str | None = Header(default=None), dry_run: bool = False):
    raw = json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    if not _verify_signature(raw, x_hub_signature_256, x_signature):
        raise HTTPException(status_code=401, detail="invalid_signature")
    ALERTS_HTTP.labels(src="http").inc()
    sel = decide_policy(body)
    if not dry_run:
        save_policy(sel)
    return {"ok": True, "selected": sel, "dry_run": bool(dry_run)}
