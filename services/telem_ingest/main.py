from libs.runtime.service_entry import run as _svc_run
from fastapi import FastAPI
app = FastAPI(title='Nereus Component')

from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('services.telem_ingest')

# Auto-generated entrypoint
def main():
    print('Starting module:', __name__)

if __name__ == "__main__":
    _svc_run(_svc_run)
# --- Telemetry Verify hook (auto-inyectado) ---

try:
    from services.observability.telemetry_sign import verify as _telem_verify
    def _verify_in(envelope:dict)->bytes|None:
        ok, payload = _telem_verify(envelope)
        return payload if ok else None
except Exception as _e:
    pass

# --- Alert sink (auto-inyectado) ---

try:
    import json, os, yaml
    _alerts_cfg = yaml.safe_load(open("data/configs/alerts.yaml","r",encoding="utf-8"))
    def publish_alert_envelope(envelope:dict)->bool:
        logp = _alerts_cfg.get("sink",{}).get("file_log","data/alerts/log.jsonl")
        os.makedirs(os.path.dirname(logp), exist_ok=True)
        with open(logp,"a",encoding="utf-8") as f:
            f.write(json.dumps(envelope, ensure_ascii=False)+"\n")
        return True
except Exception as _e:
    pass