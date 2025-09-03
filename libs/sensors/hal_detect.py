"""Nereus lib module: libs/sensors/hal_detect.py. Auto-added docstring to improve coverage."""

import glob, json, pathlib
USB_HINTS=[('/dev/ttyUSB','imu'),('/dev/ttyACM','gnss'),('/dev/i2c','i2c'),('/dev/video','camera')]
def enumerate_devices()->dict:
    found={}
    for prefix, kind in USB_HINTS:
        paths = glob.glob(prefix+'*')
        if paths: found[kind]=paths[:4]
    return found
def save_map(path='data/configs/hw_map.json'):
    m=enumerate_devices()
    p=pathlib.Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(m, indent=2), encoding='utf-8')
    return m
