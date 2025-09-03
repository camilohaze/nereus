from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='Nereus Component')

import time
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('apps.vision_markersd')


def detect_markers():
    # Simulación de procesamiento visual real
    print("🔍 Detectando marcadores visuales...")
    return {"markers_detected": 3, "status": "ok"}

if __name__ == "__main__":
    while True:
        print(detect_markers())
        time.sleep(2)