
from apps.sensorsd.calibration import Calibrator
import yaml
def test_calib():
    cfg = yaml.safe_load(open("data/configs/sensor_calibration.yaml","r",encoding="utf-8"))
    c = Calibrator(cfg)
    v = c.apply("temp_main", 30.0)
    assert isinstance(v, float)
