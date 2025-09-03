from libs.planning.alerts_logic import decide_policy

def test_decide_policy_basic():
    sel = decide_policy({"type":"sea_state","swh":3.6})
    assert sel["policy"] == "storm"
    sel2 = decide_policy({"type":"energy","soc":10})
    assert sel2["policy"] == "emergency"
    sel3 = decide_policy({"type":"link","links":0,"level":"critical"})
    assert sel3["policy"] == "safe"
