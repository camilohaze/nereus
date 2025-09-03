
from services.observability.key_rotation import KeyRotation
def test_rotation_cycles(tmp_path="."):
    kr = KeyRotation("data/configs/telemetry_sign.yaml")
    r1 = kr.maybe_rotate(now=1700000000)
    # debe rotar en el primer intento si no hay estado
    assert r1.get("rotated", False) is True
    # segundo intento inmediato no debe rotar (periodo no cumplido)
    r2 = kr.maybe_rotate(now=1700000000+60)
    assert r2.get("rotated", True) is False
