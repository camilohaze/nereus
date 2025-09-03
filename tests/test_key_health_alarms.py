
from services.observability.key_health import key_health
def test_health_schema():
    h = key_health(now=1700000000)
    assert "status" in h and "keys_count" in h and isinstance(h["alarms"], list)
