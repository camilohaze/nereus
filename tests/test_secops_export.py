
import os
from services.observability.secops_export import export_snapshot

def test_export_exists():
    r = export_snapshot()
    assert r["ok"] is True and os.path.exists(r["path"])
