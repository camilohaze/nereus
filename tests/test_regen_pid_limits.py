
from apps.energyd.thermal_guard import ThermalGuard
from ros2.nodes.motor.regen_pid import PID
def test_pid_and_thermal():
    tg = ThermalGuard("data/configs/regen_pid.yaml")
    assert tg.allow_regen(60.0) is True
    assert tg.allow_regen(120.0) is False
    pid = PID(0.5,0.1,0.0)
    u = pid.step(target=5.0, value=0.0, dt=0.1)
    assert 0.0 <= u <= 1.0
