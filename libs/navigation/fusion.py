"""Nereus lib module: libs/navigation/fusion.py. Auto-added docstring to improve coverage."""
from dataclasses import dataclass

@dataclass
class HeadingState:
    heading_deg: float
    bias: float

class SimpleFusion:
    def __init__(self):
        self.bias = 0.0
    def update(self, gyro_z_dps: float, mag_deg: float, dt: float) -> HeadingState:
        pred = (self.bias + gyro_z_dps*dt) % 360.0
        # corrección hacia magnetómetro si no es un salto grande
        diff = (mag_deg - pred + 180) % 360 - 180
        if abs(diff) < 30.0:
            pred = 0.9*pred + 0.1*mag_deg
        self.bias = pred
        return HeadingState(heading_deg=pred, bias=self.bias)
