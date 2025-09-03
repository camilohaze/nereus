from typing import Dict, Any
from libs.safety.health_gate import DEFAULT_GATE
from libs.energy.forecast import EnergyWaveForecaster
from libs.navigation.policy_multi import colregs_priority_decision
from libs.navigation.colregs_zonal import multipliers
from libs.navigation.speed_policy import speed_from_budget
from libs.navigation.adaptive_fatigue import fatigue_increment, adaptive_speed

class NavAdapter:
    def safe_loiter(self): print("[NAV] Loiter seguro")
    def set_target_speed(self, v): print(f"[NAV] Velocidad objetivo {v:.2f} kn")
    def execute_avoidance(self, action): print("[NAV] Evitación ejecutada", action)
    def command_yaw_rate(self, yaw_rate, speed, seconds):
        print(f"[NAV] Test maneuver yaw={yaw_rate}°/s speed={speed}kn t={seconds}s")

forecaster = EnergyWaveForecaster()

class MissionController:
    def __init__(self, planner):
        self.planner = planner
        self.nav = NavAdapter()
        self.fatigue_idx = 0.0

    def tick(self, telem: Dict[str, Any]) -> Dict[str,Any]:
        ok, alerts = DEFAULT_GATE.check(telem)
        if not ok:
            self.nav.safe_loiter()
            return {"ok":False, "alerts":alerts}

        fc = forecaster.predict(telem)
        v_cmd = speed_from_budget(fc, telem)
        # Fatiga acumulada
        hs = float(fc.get('hs_m', 0.8))
        self.fatigue_idx += fatigue_increment(hs)
        v_cmd = adaptive_speed(v_cmd, hs, self.fatigue_idx)
        self.nav.set_target_speed(v_cmd)

        contacts = telem.get("ais_targets", [])
        m = multipliers(telem.get('lat',0.0), telem.get('lon',0.0))
        telem2 = dict(telem); telem2['cpaK']=m['cpaK']; telem2['tcpaK']=m['tcpaK']
        action = colregs_priority_decision(contacts, telem2)
        if action.get("avoid"):
            self.nav.execute_avoidance(action)

        return {"ok":True, "v_cmd":v_cmd, "forecast":fc, "action":action}

    def test_maneuver(self, yaw_rate=5.0, seconds=3.0, speed=0.5):
        self.nav.command_yaw_rate(yaw_rate, speed, seconds)
