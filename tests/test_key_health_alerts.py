
import os, json
from services.observability.alerts import maybe_emit_key_health
from services.telem_ingest.main import publish_alert_envelope

def test_alerts_to_log():
    env = maybe_emit_key_health(now=1700000000)
    if env:
        ok = publish_alert_envelope(env)
        assert ok is True
        p = "data/alerts/log.jsonl"
        assert os.path.exists(p)
