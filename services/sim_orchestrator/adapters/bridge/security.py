
import os, time, json
from typing import Optional, Dict, Any
from fastapi import Header, HTTPException
import jwt
from sqlalchemy import text
from .jwks import JWKSCache, b64url_decode
from .settings import SETTINGS
from .db import SessionLocal

API_KEY = os.getenv("API_KEY")
JWT_SECRET = os.getenv("JWT_SECRET")
JWT_JWKS_URL = os.getenv("JWT_JWKS_URL")
JWT_AUDIENCE = os.getenv("JWT_AUDIENCE")
JWT_ISSUER = os.getenv("JWT_ISSUER")
JWT_REQUIRED_ROLE = os.getenv("JWT_REQUIRED_ROLE","sim:run")
JWT_JTI_TTL_SECONDS = int(os.getenv("JWT_JTI_TTL_SECONDS","3600"))
_jwks = JWKSCache(JWT_JWKS_URL, ttl=300) if JWT_JWKS_URL else None

def _verify_jti(jti: str) -> bool:
    if not jti: return True
    db = SessionLocal()
    try:
        db.execute(text("""CREATE TABLE IF NOT EXISTS token_jti (
            jti TEXT PRIMARY KEY, created_at INTEGER
        )"""))
        cutoff = int(time.time()) - JWT_JTI_TTL_SECONDS
        db.execute(text("DELETE FROM token_jti WHERE created_at < :c"), {"c": cutoff})
        try:
            db.execute(text("INSERT INTO token_jti (jti, created_at) VALUES (:j, :t)"), {"j": jti, "t": int(time.time())})
            db.commit()
            return True
        except Exception:
            return False
    finally:
        db.close()

def _roles_ok(claims: Dict[str,Any]) -> bool:
    roles = claims.get("roles") or claims.get("roles[]") or []
    if isinstance(roles, str): roles=[roles]
    required = JWT_REQUIRED_ROLE.split(",") if JWT_REQUIRED_ROLE else []
    return all(r in roles for r in required)

def verify_jwt(token: str) -> Dict[str,Any]:
    if not token: raise HTTPException(401, "missing token")
    options = {"verify_signature": True, "verify_aud": bool(JWT_AUDIENCE), "verify_iss": bool(JWT_ISSUER)}
    if _jwks:
        header = json.loads(b64url_decode(token.split('.')[0]))
        kid = header.get("kid"); alg = header.get("alg","RS256")
        if alg not in ("RS256","RS384","RS512"): raise HTTPException(401, "alg not allowed")
        keys = _jwks.get().get("keys",[])
        key = next((k for k in keys if k.get("kid")==kid), None)
        if not key: raise HTTPException(401, "kid not found")
        public_key = jwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(key))
        claims = jwt.decode(token, public_key, algorithms=[alg], audience=JWT_AUDIENCE, issuer=JWT_ISSUER, options=options)
    else:
        if not JWT_SECRET: raise HTTPException(401, "no JWT secret configured")
        claims = jwt.decode(token, JWT_SECRET, algorithms=["HS256"], audience=JWT_AUDIENCE, issuer=JWT_ISSUER, options=options)
    if not _roles_ok(claims): raise HTTPException(403, "insufficient role")
    if not _verify_jti(claims.get("jti")): raise HTTPException(401, "replayed token")
    return claims

def require_auth(x_api_key: Optional[str] = Header(default=None), authorization: Optional[str]=Header(default=None)):
    if API_KEY and x_api_key==API_KEY:
        return {"sub":"api_key"}
    if authorization and authorization.lower().startswith("bearer "):
        token=authorization.split(" ",1)[1]
        return verify_jwt(token)
    raise HTTPException(401, "unauthorized")
