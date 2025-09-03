
from fastapi import APIRouter, Request

router = APIRouter(prefix="/auth", tags=["auth"])

@router.get("/whoami")
def whoami(request: Request):
    return {
        "client_verify": request.headers.get("x-client-verify"),
        "client_dn": request.headers.get("x-client-dn"),
        "authz": request.headers.get("authorization","").split(" ")[0] if request.headers.get("authorization") else None
    }
