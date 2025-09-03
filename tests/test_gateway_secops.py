
from services.api_gateway.internal import get_secops_snapshot
def test_secops_signature():
    code, body = get_secops_snapshot("127.0.0.1", "/_internal/secops", "")
    assert isinstance(code, int) and isinstance(body, str)
