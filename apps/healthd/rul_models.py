
import math, time, statistics

class RULModel:
    def __init__(self, thresholds):
        self.th = thresholds or {}

    def battery_soh_rul(self, soh: float):
        warn = self.th.get("battery",{}).get("warn",0.75)
        crit = self.th.get("battery",{}).get("crit",0.60)
        state = "OK"
        if soh <= crit: state = "CRIT"
        elif soh <= warn: state = "WARN"
        return {"soh": soh, "state": state}

    def motor_health(self, temp_c: float, vib_g: float):
        mt = self.th.get("motor",{})
        state = "OK"
        if temp_c >= mt.get("temp_c_crit",95) or vib_g >= mt.get("vibration_g_crit",2.5):
            state = "CRIT"
        elif temp_c >= mt.get("temp_c_warn",85) or vib_g >= mt.get("vibration_g_warn",1.5):
            state = "WARN"
        return {"temp_c": temp_c, "vibration_g": vib_g, "state": state}

    def turbine_rpm(self, drop_pct: float):
        tt = self.th.get("turbines",{})
        state = "OK"
        if drop_pct >= tt.get("rpm_drop_pct_crit",30):
            state = "CRIT"
        elif drop_pct >= tt.get("rpm_drop_pct_warn",15):
            state = "WARN"
        return {"rpm_drop_pct": drop_pct, "state": state}
