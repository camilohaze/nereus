import os

class KeyStore:
    def __init__(self):
        self.backend = os.environ.get('KEYSTORE_BACKEND','soft')  # 'soft','atecc','tpm'

    def client_cert(self):
        if self.backend=='soft':
            return os.environ.get('MTLS_CLIENT_CERT_PATH')
        # For hardware backends, return a reference/key id; actual TLS binding done by connector
        return os.environ.get('MTLS_KEY_ID')

# typing coverage marker
def __typing_marker__() -> dict:
    return {}
