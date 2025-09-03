
from fastapi import APIRouter, HTTPException, Header, Body
import pathlib, json, base64, time, yaml
from libs.security.crypto import gen_keypair

router = APIRouter(prefix="/security/keys", tags=["security-keys"])
KEYS_P = pathlib.Path("data/keys/ingestor_keys.json")
CFG = yaml.safe_load(pathlib.Path("data/configs/security.yaml").read_text(encoding="utf-8"))

def _load()->dict:
    if not KEYS_P.exists(): return {}
    return json.loads(KEYS_P.read_text(encoding="utf-8"))

def _save(obj: dict):
    KEYS_P.parent.mkdir(parents=True, exist_ok=True)
    KEYS_P.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

def _require_admin(token: str|None):
    admin = (CFG.get("admin") or {}).get("token","")
    if not admin or token != admin:
        raise HTTPException(status_code=403, detail="Forbidden")

@router.get("")
def list_keys():
    ks = _load()
    out = {"current": ks.get("current",{}).get("key_id"), "keys": []}
    for k,v in ks.items():
        if k=="current": continue
        out["keys"].append({"key_id": k, "has_private": bool(v.get("private_key_b64"))})
    return out

@router.get("/public")
def current_public():
    ks = _load()
    cur = ks.get("current",{})
    kid = cur.get("key_id","k1")
    # si hay entrada dedicada
    pub = ks.get(kid,{}).get("public_key_b64") or cur.get("public_key_b64","")
    if not pub:
        raise HTTPException(status_code=404, detail="No hay clave pública actual")
    return {"key_id": kid, "public_key_b64": pub}

@router.post("/rotate")
def rotate(admin_token: str = Header(default=None), body: dict = Body(default={})):
    _require_admin(admin_token)
    ks = _load()
    # generar o usar provista
    if "public_key_b64" in body and "private_key_b64" in body and "key_id" in body:
        kid = str(body["key_id"])
        pair = {"public_key_b64": body["public_key_b64"], "private_key_b64": body["private_key_b64"], "created_ts": time.time()}
    else:
        pair = gen_keypair(); kid = body.get("key_id") or f"k{int(time.time())}"
        pair = {"public_key_b64": pair["public_key_b64"], "private_key_b64": pair["private_key_b64"], "created_ts": time.time()}
    # guardar
    ks[kid] = pair
    ks["current"] = {"key_id": kid, "public_key_b64": pair["public_key_b64"]}
    _save(ks)
    return {"ok": True, "key_id": kid}
