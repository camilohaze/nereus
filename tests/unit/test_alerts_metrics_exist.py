from importlib import import_module

def test_alerts_metrics_symbols():
    m = import_module("services.api_gateway.alerts_nats")
    # Ensure counters exist
    assert hasattr(m, "ALERTS_NATS")
    assert hasattr(m, "ALERTS_FAIL")
    assert hasattr(m, "ALERTS_RETRY")
