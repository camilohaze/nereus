from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='DTN')

from libs.observability.bootstrap import init as _nereus_obs_init
_nereus_obs_init('services.dtn')

# Auto-generated entrypoint
def main():
    print('Starting module:', __name__)

if __name__ == "__main__":
    _svc_run(_svc_run)
from pydantic import BaseModel
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])


_DTN = {"ultra": False}

class UltraIn(BaseModel):
    enable: bool = False

@app.post("/ultra")
def dtn_ultra(payload: UltraIn):
    _DTN["ultra"] = bool(payload.enable)
    return {"ok": True, "dtn": _DTN}