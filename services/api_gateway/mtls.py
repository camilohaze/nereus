
from fastapi import APIRouter
from libs.security.keystore import build_ssl_context

router = APIRouter(prefix="/mtls", tags=["mtls"])

@router.get("/status")
def mtls_status():
    from libs.security.keystore import has_pkcs11, has_tpm
    return {"pkcs11": has_pkcs11(), "tpm": has_tpm()}
