
from services.observability.crypto_audit_runner import run_once
def test_runner_executes():
    res = run_once(".")
    assert res["saved"] is True and "diff" in res
