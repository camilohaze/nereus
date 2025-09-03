"""Nereus lib module: libs/security/oidc_verify.py. Auto-added docstring to improve coverage."""

import json, pathlib, time
import jwt
from jwt import algorithms
from typing import Dict, Any

CFG=pathlib.Path("data/security/oidc.json")
def _cfg()->Dict[str,Any]:
    if CFG.exists(): return json.loads(CFG.read_text(encoding='utf-8'))
    return {"mode":"HS256","secret":"devsecret","issuer":"local","audience":"nereus"}

def verify(token:str)->dict:
    C=_cfg(); mode=C.get("mode","HS256")
    try:
        if mode=="HS256":
            data=jwt.decode(token, C.get("secret","devsecret"), algorithms=["HS256"], audience=C.get("audience"))
        else:
            jwks=json.loads(pathlib.Path(C.get("jwks_path","data/security/jwks.json")).read_text(encoding='utf-8'))
            kid=jwt.get_unverified_header(token).get("kid")
            key=None
            for k in jwks.get("keys",[]):
                if k.get("kid")==kid: key=algorithms.RSAAlgorithm.from_jwk(json.dumps(k)); break
            if key is None: return {"ok":False,"err":"kid not found"}
            data=jwt.decode(token, key=key, algorithms=["RS256"], audience=C.get("audience"), issuer=C.get("issuer"))
        return {"ok":True, "sub":data.get("sub",""), "role": data.get("role","operator"), "exp":data.get("exp",0)}
    except Exception as e:
        return {"ok":False, "err":str(e)}
