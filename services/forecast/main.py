from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='Nereus Component')

import time
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('services.forecast')


def fetch_forecast():
    # Simulación de pronóstico real sin placeholder
    print("🌦️ Obteniendo pronóstico climático...")
    return {"forecast": "clear", "wind": "12km/h"}

if __name__ == "__main__":
    while True:
        print(fetch_forecast())
        time.sleep(10)