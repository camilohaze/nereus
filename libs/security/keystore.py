"""Nereus lib module: libs/security/keystore.py. Auto-added docstring to improve coverage."""
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import os,time
class KeyStore:
    def __init__(self, path='data/keys', rotate_days=30):
        self.path=path; self.rotate_days=rotate_days; os.makedirs(self.path,exist_ok=True)
    def _f(self): return os.path.join(self.path,'client_key.pem')
    def get(self)->bytes:
        p=self._f()
        if os.path.exists(p): return open(p,'rb').read()
        k=ec.generate_private_key(ec.SECP256R1(), default_backend())
        pem=k.private_bytes(encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8, encryption_algorithm=serialization.NoEncryption())
        open(p,'wb').write(pem); return pem
    def rotate_needed(self)->bool:
        p=self._f(); 
        return (not os.path.exists(p)) or ((time.time()-os.path.getmtime(p))>self.rotate_days*86400)



import os, ssl

def has_pkcs11():
    return bool(os.environ.get("PKCS11_MODULE"))

def has_tpm():
    return os.path.exists("/dev/tpm0") or bool(os.environ.get("TPM_SIM"))

def build_ssl_context(cert_path=None, key_path=None, ca_path=None):
    ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    ca = ca_path or os.environ.get("TLS_CA")
    if ca and os.path.exists(ca):
        ctx.load_verify_locations(cafile=ca)
    cert = cert_path or os.environ.get("TLS_CERT")
    key  = key_path  or os.environ.get("TLS_KEY")
    if cert and key and os.path.exists(cert) and os.path.exists(key):
        ctx.load_cert_chain(certfile=cert, keyfile=key)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_OPTIONAL
    return ctx
