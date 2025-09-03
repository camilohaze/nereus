from fastapi import APIRouter
from typing import Dict
from apps.controller.mission_control import MissionController
from apps.navstack.planner import Planner

router = APIRouter(prefix="/telem", tags=["telemetry"])
controller = MissionController(Planner())

@router.get("/summary")
def summary()->Dict:
    telem = {"payload_kg": 20, "depth_m": 0.0, "soc": 0.68,
             "links_up": 2, "hull_closed": True, "mppts_ok": True, "ris_ok": True,
             "wh_avail": 2000, "wh_need_next_h": 400, "local_hour": 12.0,
             "ais_targets": []}
    res = controller.tick(telem)
    if not res["ok"]:
        alerts = list(res.get("alerts", {}).keys())
        return {"soc": telem["soc"], "links_up": telem["links_up"],
                "energy_balance_wh_h": 0, "alerts": alerts}
    return {"soc": telem["soc"], "links_up": telem["links_up"],
            "energy_balance_wh_h": res["forecast"]["energy_balance_wh_h"],
            "alerts": []}
