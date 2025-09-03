from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='Nereus Component')

import time
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('services.hil')


def run_hil_simulation():
    # Hardware-in-the-loop dummy simulation runner
    print("🧪 Ejecutando simulación HIL...")
    return {"hil_status": "running"}

if __name__ == "__main__":
    while True:
        print(run_hil_simulation())
        time.sleep(3)