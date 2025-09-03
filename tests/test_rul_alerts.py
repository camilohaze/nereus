
from apps.healthd.rul_models import RULModel
import yaml
def test_rul():
    th = yaml.safe_load(open("data/configs/rul_thresholds.yaml","r",encoding="utf-8"))
    m = RULModel(th)
    b = m.battery_soh_rul(0.58); assert b["state"]=="CRIT"
    mtr = m.motor_health(90, 0.8); assert mtr["state"] in ("WARN","CRIT")
