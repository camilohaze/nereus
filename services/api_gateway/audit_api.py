
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import PlainTextResponse
from .security import require_role
import pathlib, json, itertools

router = APIRouter(prefix="/audit", tags=["audit"])

AUDIT_ND = pathlib.Path("logs/audit.ndjson")
AUDIT_CSV = pathlib.Path("docs/OPS/reports/audit/audit.csv")

@router.get("/list")
def list_audit(request: Request, limit: int = 200):
    require_role(request, "admin")
    if not AUDIT_ND.exists(): return {"items": []}
    items = []
    # leer al revés (últimas N)
    with AUDIT_ND.open("r", encoding="utf-8") as f:
        lines = f.readlines()
    for ln in reversed(lines[-limit:]):
        try:
            items.append(json.loads(ln))
        except Exception:
            continue
    return {"items": items}

@router.get("/csv", response_class=PlainTextResponse)
def csv_audit(request: Request):
    require_role(request, "admin")
    if not AUDIT_CSV.exists(): return PlainTextResponse("", status_code=204)
    return PlainTextResponse(AUDIT_CSV.read_text(encoding="utf-8"))
