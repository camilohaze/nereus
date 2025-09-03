
from services.observability.dashboard import integrity_dashboard
def test_dashboard_basic():
    d = integrity_dashboard()
    assert "integrity" in d and "security" in d
