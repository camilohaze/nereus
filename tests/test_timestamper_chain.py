
import os
from services.observability.timestamper import stamp, stamp_manifest_signature

def test_stamp_chain():
    # anclar bytes arbitrarios
    r = stamp(b"hello")
    assert r["ok"] is True
    # anclar firma de manifest (si existe)
    r2 = stamp_manifest_signature()
    assert "ts" in r2
    assert os.path.exists("data/integrity/secure_chain.log")
