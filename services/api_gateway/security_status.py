
from fastapi import APIRouter
import pathlib, yaml, json, os

router = APIRouter(prefix="/security", tags=["security-status"])

@router.get("/status")
def status():
    cfg = yaml.safe_load(pathlib.Path("data/configs/security.yaml").read_text(encoding="utf-8"))
    # Validar existencia de certs (si estan configurados)
    tls = cfg.get("tls_client",{})
    certs = {}
    for k in ("ca_cert","client_cert","client_key"):
        v = tls.get(k)
        certs[k] = {"path": v, "exists": bool(v and pathlib.Path(v).exists())}
    # mTLS requerido segun proxy
    transport = cfg.get("transport",{})
    return {
        "transport": transport,
        "e2e": cfg.get("e2e",{}),
        "tls_client": tls,
        "certs": certs
    }
