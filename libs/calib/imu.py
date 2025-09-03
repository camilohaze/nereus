"""Nereus lib module: libs/calib/imu.py. Auto-added docstring to improve coverage."""

import json, pathlib, random
BASE=pathlib.Path("data/calibrations"); BASE.mkdir(parents=True, exist_ok=True)
IMU=BASE/"imu.json"
def run_calibration():
    # simula offsets
    off={'gx_bias': random.uniform(-0.02,0.02), 'gy_bias': random.uniform(-0.02,0.02), 'gz_bias': random.uniform(-0.02,0.02)}
    IMU.write_text(json.dumps(off, indent=2), encoding='utf-8'); return off
def load():
    if IMU.exists(): import json; return json.loads(IMU.read_text(encoding='utf-8'))
    return {'gx_bias':0,'gy_bias':0,'gz_bias':0}
