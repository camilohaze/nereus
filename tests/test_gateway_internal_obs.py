
from services.api_gateway.internal import get_observability_snapshot
def test_internal_endpoint_signature():
    # No valid token here; solo verificamos que devuelve tupla (code, json_str)
    code, body = get_observability_snapshot("127.0.0.1", "/_internal/obs", "")
    assert isinstance(code, int) and isinstance(body, str)
