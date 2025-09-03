
import yaml
from apps.navstack.fusion_graph import FusionGraph
def test_graph_failover():
    cfg = yaml.safe_load(open("data/configs/fusion_graph.yaml","r",encoding="utf-8"))
    g = FusionGraph(cfg)
    p1 = g.propose({"imu":"OK","gps":"FAIL","vision":"OK"})
    assert "imu" in p1 and "vision" in p1 and "gps" not in p1
