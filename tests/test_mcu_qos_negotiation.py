
from apps.sensorsd.mcu_handshake import MCUHandshake
def test_qos():
    hs = MCUHandshake("data/configs/mcu_caps.yaml")
    n = hs.negotiate({"spi": True, "adc": True})
    assert n["sample_hz"]>=20 and n["precision_bits"]>=12
