
from services.observability.telemetry_sign import sign, verify
def test_kid_rotation():
    env = sign("telemetry/pose", b"{}", now=1700000000)  # usa active_kid actual
    ok, payload = verify(env)
    assert ok is True and payload == b"{}"
