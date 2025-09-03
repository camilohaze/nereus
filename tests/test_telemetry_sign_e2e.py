
from services.observability.telemetry_sign import sign, verify
def test_sign_verify():
    env = sign("telemetry/pose", b"{}", now=1700000000)
    ok, payload = verify(env)
    assert ok is True and payload == b"{}"
