
import json, time
from services.observability.key_rotation import KeyRotation
from services.observability.telemetry_sign import sign, verify

def test_grace_accepts_prev_kid():
    kr = KeyRotation("data/configs/telemetry_sign.yaml")
    # rotar ahora para empujar el activo a siguiente y guardar el anterior en 'history'
    r = kr.maybe_rotate(now=1700000000)
    # firmar con el KID previo (que quedó en history)
    st = json.load(open("data/security/key_rotation_state.json","r",encoding="utf-8"))
    prev_kid = (st.get("history") or [])[-1]["kid"]
    env = sign("telemetry/pose", b"{}", now=1700000001)
    # forzar el envelope a usar el prev_kid simulando dispositivo rezagado
    env["kid"] = prev_kid
    ok, _ = verify(env)
    assert ok is True
