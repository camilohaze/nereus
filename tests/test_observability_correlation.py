
from services.observability.correlation import correlate
def test_corr_runs():
    r = correlate(alerts_log="data/alerts/log.jsonl", last_manifest="data/integrity/last_manifest.json", prev_manifest="data/integrity/last_manifest.json")
    assert "alerts" in r and "integrity" in r
