
import os, json, time
from .correlation import correlate
from .timestamper import stamp_manifest_signature

def export_snapshot(out_dir="observability/exports"):
    os.makedirs(out_dir, exist_ok=True)
    ts = int(time.time())
    snap = {
        "ts": ts,
        "correlation": correlate("data/alerts/log.jsonl", "data/integrity/last_manifest.json", "data/integrity/last_manifest.json"),
        "timestamper": stamp_manifest_signature()
    }
    path = os.path.join(out_dir, f"secops-{ts}.json")
    json.dump(snap, open(path,"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    return {"ok": True, "path": path, "ts": ts}
