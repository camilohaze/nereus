
from services.api_gateway.internal import get_selfcheck_snapshot
def test_selfcheck_signature():
    code, body = get_selfcheck_snapshot("127.0.0.1", "/_internal/selfcheck", "")
    assert isinstance(code, int) and isinstance(body, str)
