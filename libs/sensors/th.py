from __future__ import annotations

"""Nereus lib module: libs/sensors/th.py. Auto-added docstring to improve coverage."""

import os
from typing import Tuple
from libs.common.errors import HardwareNotAvailable, ConfigurationError

class THSensor:
    def __init__(self, backend: str|None=None, **kwargs):
        self.backend = (backend or os.environ.get("TH_BACKEND")).lower() if (backend or os.environ.get("TH_BACKEND")) else None
        self.kwargs = kwargs
        if not self.backend:
            raise ConfigurationError("TH_BACKEND no configurado (bme280|sht31|dht22)")

    def read(self) -> Tuple[float,float]:
        if self.backend == "bme280":
            try:
                import smbus2  # type: ignore
                import bme280   # type: ignore
            except Exception as e:
                raise HardwareNotAvailable(f"BME280 no disponible: {e}")
            bus = int(self.kwargs.get("bus", os.environ.get("I2C_BUS", 1)))
            addr = int(self.kwargs.get("addr", os.environ.get("BME280_ADDR", "0x76")), 16)
            bus = smbus2.SMBus(bus)
            cal = bme280.load_calibration_params(bus, addr)
            data = bme280.sample(bus, addr, cal)
            return float(data.temperature), float(data.humidity)
        if self.backend == "sht31":
            try:
                import board, busio  # type: ignore
                import adafruit_sht31d  # type: ignore
            except Exception as e:
                raise HardwareNotAvailable(f"SHT31 no disponible: {e}")
            i2c = busio.I2C(board.SCL, board.SDA)
            sensor = adafruit_sht31d.SHT31D(i2c, address=int(self.kwargs.get("addr", os.environ.get("SHT31_ADDR","0x44")),16))
            return float(sensor.temperature), float(sensor.relative_humidity)
        if self.backend == "dht22":
            try:
                import Adafruit_DHT  # type: ignore
            except Exception as e:
                raise HardwareNotAvailable(f"DHT22 no disponible: {e}")
            pin = int(self.kwargs.get("pin", os.environ.get("DHT_PIN","4")))
            humidity, temperature = Adafruit_DHT.read_retry(Adafruit_DHT.DHT22, pin)
            if humidity is None or temperature is None:
                raise HardwareNotAvailable("DHT22 lectura inválida")
            return float(temperature), float(humidity)
        raise ConfigurationError(f"Backend TH no soportado: {self.backend}")
