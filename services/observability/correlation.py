
import json, os, yaml
from .crypto_audit import compare_manifests
CFG = "data/configs/integrity_hmac.yaml"

def correlate(alerts_log="data/alerts/log.jsonl", last_manifest=None, prev_manifest=None):
    res = {"alerts": 0, "by_type": {}, "integrity": {}, "findings": []}
    # Cargar alertas
    if os.path.exists(alerts_log):
        for line in open(alerts_log,"r",encoding="utf-8"):
            try:
                env = json.loads(line.strip())
                payload = env.get("p") or env.get("payload_b64") or ""
                # No decodificamos HMAC aquí; asumimos ingest ya validó. Contar tipo por topic
                topic = env.get("t") or env.get("topic","observability/key_health")
                res["alerts"] += 1
                res["by_type"][topic] = res["by_type"].get(topic,0)+1
            except Exception:
                pass
    # Comparar manifests si provistos
    if last_manifest and prev_manifest and os.path.exists(last_manifest) and os.path.exists(prev_manifest):
        lm = json.load(open(last_manifest,"r",encoding="utf-8"))
        pm = json.load(open(prev_manifest,"r",encoding="utf-8"))
        diff = compare_manifests(pm, lm)
        res["integrity"]["diff"] = diff
        # Heurística: si hay archivos cambiados bajo services/security o data/configs de keys → marcar hallazgo
        interesting = [p for p in diff.get("changed",[]) if p.startswith("services/") or p.startswith("data/configs/")]
        if interesting:
            res["findings"].append({"type":"integrity_change", "paths": interesting})
    return res
