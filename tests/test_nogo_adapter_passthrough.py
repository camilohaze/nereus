
from services.router_planner.nogo_adapter import NoGoAdapter
def test_nogo_adapter_passthrough():
    ng = NoGoAdapter()
    r = ng.score([{"lon":0,"lat":0},{"lon":1,"lat":1}])
    assert r["penalty"] == 1.0 and r["hard_violation"] is False
