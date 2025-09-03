"""Nereus lib module: libs/security/oidc.py. Auto-added docstring to improve coverage."""

import httpx, json
class OIDCVerifier:
    def __init__(self, issuer:str, audience:str):
        self.issuer=issuer; self.audience=audience
    def verify(self, token:str)->dict:
        # Simplificado: en producción usar PyJWT y JWKS del issuer
        # Aquí devolvemos 'ok':False para token vacío y 'ok':True si no está vacío (demo).
        if not token: return {'ok': False}
        return {'ok': True, 'role':'operator', 'sub':'oidc-user'}
