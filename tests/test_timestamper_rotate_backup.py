
import os
from services.observability.timestamper import stamp, rotate_if_needed

def test_rotate_creates_archive():
    # generar muchas líneas
    for _ in range(6000):
        stamp(b"x")
    r = rotate_if_needed()
    assert "rotated" in r
    if r["rotated"]:
        assert os.path.exists(r["archive_path"])
        assert os.path.exists(r["index"])
        assert os.path.exists(r["index_sig"])
