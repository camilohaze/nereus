
from services.router_planner.multi_objective import MultiObjectivePlanner
def test_multiobj_score():
    p = MultiObjectivePlanner("data/configs/router_multiobj.yaml")
    s_good, q_good = p.score_edge(10, 8, 0.5, 8, 1.5, features=600, inliers=350, track_len=60)
    s_bad,  q_bad  = p.score_edge(10, 8, 2.0, 25, 0.0, features=50,  inliers=10,  track_len=10)
    assert s_good < s_bad and q_good > q_bad
