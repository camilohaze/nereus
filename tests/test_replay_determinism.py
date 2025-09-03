
from services.replay.encoder import DeltaEncoder
def test_delta_encode_decode():
    enc = DeltaEncoder()
    a = enc.encode({"x":1,"y":2})
    b = enc.encode({"x":1,"y":3})
    da = enc.decode(a); db = enc.decode(b)
    assert db["y"]==3 and da["x"]==1
