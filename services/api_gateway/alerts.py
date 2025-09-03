from fastapi import APIRouter, Query
from pathlib import Path
import json

router = APIRouter(prefix="/alerts", tags=["alerts"])
ALERTS_DIR = Path("data/alerts")

def _iter_jsonl(p: Path):
    if not p.exists():
        return []
    lines = []
    try:
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                lines.append(json.loads(line))
            except Exception:
                continue
    except Exception:
        return []
    return lines

@router.get("")
def list_alerts(limit: int = Query(100, ge=1, le=1000)):
    items = []
    if ALERTS_DIR.exists():
        for fp in sorted(ALERTS_DIR.glob("*.jsonl"))[-10:]:  # últimas 10 fuentes
            items.extend(_iter_jsonl(fp))
    # limitar
    items = items[-limit:]
    return {"count": len(items), "items": items}
