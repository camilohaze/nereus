from __future__ import annotations


from typing import Any, Dict
import json, pathlib, time, csv

AUDIT_ND = pathlib.Path("logs/audit.ndjson")
AUDIT_DIR = pathlib.Path("docs/OPS/reports/audit"); AUDIT_DIR.mkdir(parents=True, exist_ok=True)

def _actor_from_request(request)->Dict[str,Any]:
    hdr = request.headers
    return {
        "mTLS": (hdr.get("x-client-verify","").upper()=="SUCCESS"),
        "dn": hdr.get("x-client-dn"),
        "auth": hdr.get("authorization","")[:16]+"..." if hdr.get("authorization") else None,
        "ip": hdr.get("x-forwarded-for") or request.client.host if request.client else None
    }

def audit_write(request, event: str, data: Dict[str,Any]):
    ts = time.time()
    rec = {"ts": ts, "event": event, "actor": _actor_from_request(request), "data": data}
    AUDIT_ND.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT_ND.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False)+"\n")
    # snapshot CSV (append)
    csvp = AUDIT_DIR/"audit.csv"
    new = not csvp.exists()
    with csvp.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["ts","event","actor_mtls","actor_dn","actor_ip","summary"])
        summary = (data.get("summary") if isinstance(data.get("summary"), str) else json.dumps(data, ensure_ascii=False)[:200])
        w.writerow([int(ts), event, rec["actor"]["mTLS"], rec["actor"]["dn"], rec["actor"]["ip"], summary])
    # copia última vista JSON (para UI rápida)
    (AUDIT_DIR/"audit_last.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
    return rec
