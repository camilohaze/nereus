
from apps.navstack.fail_silent import FailSilentGuard
from services.autopilot.fail_silent import FailSilentAutopilot
def test_counters():
    nav = FailSilentGuard("data/configs/fail_silent.yaml")
    ap  = FailSilentAutopilot("data/configs/fail_silent.yaml")
    nav.allow_output("navstack", sensor_fault=True, geofence_violation=False)
    nav.allow_output("navstack", sensor_fault=False, geofence_violation=True)
    ap.allow_actuation(sensor_fault=True, geofence_violation=True)
    r1, r2 = nav.report(), ap.report()
    assert r1.get("sensor_fault",0)>=1 and r1.get("geofence_violation",0)>=1
    assert r2.get("sensor_fault",0)>=1 and r2.get("geofence_violation",0)>=1
