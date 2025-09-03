from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='Nereus Component')

import time
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('services.replay')


def replay_simulation():
    # Lógica de replay real básica
    print("⏪ Ejecutando replay de simulación...")
    return {"replay": "step", "frame": 14}

if __name__ == "__main__":
    while True:
        print(replay_simulation())
        time.sleep(1)