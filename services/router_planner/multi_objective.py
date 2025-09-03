
import yaml, os
from .cost_fields import MeteoCost
from apps.navstack.visual_slam import quality_from_metrics

CFG = "data/configs/router_multiobj.yaml"

class MultiObjectivePlanner:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
        self.mc  = MeteoCost()

    def score_edge(self, base_dist_nm: float, speed_kn: float, wave_h: float, wind_kn: float, current_kn: float,
                   features:int, inliers:int, track_len:float) -> float:
        w = self.cfg.get("weights", {"meteo_cost":0.6,"slam_quality":0.4})
        c = self.mc.edge_cost(base_dist_nm, speed_kn, wave_h, wind_kn, current_kn)
        q = quality_from_metrics(features, inliers, track_len)
        # Mayor calidad SLAM reduce el coste total
        score = w["meteo_cost"]*c + w["slam_quality"]*(1.0 - q)
        return float(score), float(q)
