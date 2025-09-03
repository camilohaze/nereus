"""Nereus lib module: libs/sensors/hal.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
import random, time
@dataclass
class Reading: kind:str; value:float; unit:str
class SensorsHAL:
    def __init__(self): self.ok=True
    def imu(self): return Reading('imu_heading_deg', random.uniform(0,360),'deg')
    def gnss(self): return Reading('gnss_fix', 1.0, 'bool')
    def temp(self): return Reading('temp_c', random.uniform(18,35),'C')
    def hum(self): return Reading('hum_pct', random.uniform(40,90),'%')
    def sonar(self): return Reading('sonar_m', random.uniform(2,50),'m')
    def mic(self): return Reading('snr_db', random.uniform(5,20),'dB')
