"""Nereus lib module: libs/security/tokens.py. Auto-added docstring to improve coverage."""

# Consolidated auth: local token issuance disabled. Verification proxies OIDC.
from .oidc_verify import verify as _oidc_verify

def issue(*args, **kwargs):
    raise RuntimeError("Local token issuance is disabled; use OIDC/OAuth2")

def check(token: str):
    return _oidc_verify(token)
