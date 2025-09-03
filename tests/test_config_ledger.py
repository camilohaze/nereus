
from services.observability.config_ledger import scan_and_record, verify_ledger

def test_ledger_cycle():
    r1 = scan_and_record()
    r2 = verify_ledger()
    assert r2["ok"] is True
