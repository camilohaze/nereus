
from services.observability.sentinel import evaluate

def test_sentinel_flags_soc():
    out = evaluate({"energy":{"soc_pct": 5.0}})
    assert out["enabled"] and not out["ok"] and any(f["key"]=="energy.soc" for f in out["findings"])
