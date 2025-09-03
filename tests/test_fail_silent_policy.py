
from apps.navstack.fail_silent import FailSilentGuard
from services.autopilot.fail_silent import FailSilentAutopilot
def test_fail_silent_nav_ap():
    nav = FailSilentGuard("data/configs/fail_silent.yaml")
    ap  = FailSilentAutopilot("data/configs/fail_silent.yaml")
    assert nav.allow_output("navstack", sensor_fault=False, geofence_violation=False) is True
    assert ap.allow_actuation(sensor_fault=True, geofence_violation=False) is False
