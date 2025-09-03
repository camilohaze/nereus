"""Nereus lib module: libs/security/oidc_discovery.py. Auto-added docstring to improve coverage."""

import json, pathlib, requests

CFG=pathlib.Path("data/security/oidc.json")

def discovery(url:str)->dict:
    try:
        return requests.get(url, timeout=5).json()
    except Exception:
        return {"issuer":"local","authorization_endpoint":"","token_endpoint":"","userinfo_endpoint":"","jwks_uri":""}

def local_cfg()->dict:
    if CFG.exists(): return json.loads(CFG.read_text(encoding="utf-8"))
    return {"issuer":"local","audience":"nereus-api","mode":"HS256"}
