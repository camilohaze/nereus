from fastapi import Request, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

class AuthBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)
    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials:
        cred = await super().__call__(request)
        # Very lightweight check; replace with real JWT/OIDC in prod
        if not cred or not cred.credentials or len(cred.credentials) < 8:
            raise HTTPException(status_code=401, detail="Invalid token")
        return cred



from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from fastapi import Body, File, UploadFile, Request
import os, jwt

class RBACMiddleware(BaseHTTPMiddleware):
    """Valida JWT y roles mínimos requeridos por cabecera X-Role o ruta."""
    def __init__(self, app, required_role="operator"):
        super().__init__(app)
        self.required_role = required_role
        self.jwt_secret = os.environ.get("API_JWT_SECRET","change-me")
    async def dispatch(self, request: Request, call_next):
        auth = request.headers.get("Authorization","")
        if not auth.startswith("Bearer "):
            return JSONResponse({"error":"missing token"}, status_code=401)
        token = auth.split(" ",1)[1]
        try:
            data = jwt.decode(token, self.jwt_secret, algorithms=["HS256"])
            roles = data.get("roles",[])
            if self.required_role not in roles:
                return JSONResponse({"error":"forbidden"}, status_code=403)
        except Exception as e:
            return JSONResponse({"error":"invalid token"}, status_code=401)
        return await call_next(request)
