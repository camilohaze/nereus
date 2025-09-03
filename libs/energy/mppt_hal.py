from __future__ import annotations

import os, time, math
from dataclasses import dataclass
from typing import Optional, List, Tuple

try:
    import minimalmodbus  # type: ignore
    HAVE_MB = True
except Exception:
    HAVE_MB = False

@dataclass
class MPPTConfig:
    port: str = os.getenv("MPPT_PORT", "/dev/ttyUSB1")
    baud: int = int(os.getenv("MPPT_BAUD", "115200"))
    slave_ids: Optional[List[int]] = None
    timeout: float = 0.2

class MPPT:
    def __init__(self, cfg: MPPTConfig) -> None:
        self.cfg = cfg
        self.devs: dict[int, object] = {}

    def connect_all(self, slave_ids: List[int]) -> bool:
        self.devs.clear()
        if not HAVE_MB:
            for sid in slave_ids:
                self.devs[sid] = object()
            return True
        for sid in slave_ids:
            inst = minimalmodbus.Instrument(self.cfg.port, sid, mode=minimalmodbus.MODE_RTU)
            inst.serial.baudrate = self.cfg.baud
            inst.serial.timeout = self.cfg.timeout
            inst.clear_buffers_before_each_transaction = True
            self.devs[sid] = inst
        return True

    def set_mode(self, sid: int, mode: str) -> bool:
        if not HAVE_MB: return True
        inst = self.devs.get(sid)
        if not inst: return False
        val = 1 if mode == 'mppt' else 0
        inst.write_register(0x1000, val, functioncode=0x06)
        return True

    def set_sweep(self, sid: int, enable: bool) -> bool:
        if not HAVE_MB: return True
        inst = self.devs.get(sid)
        if not inst: return False
        val = 1 if enable else 0
        inst.write_register(0x2000, val, functioncode=0x06)
        return True

    def read_point(self, sid: int) -> Tuple[float,float]:
        if not HAVE_MB:
            t = time.time()%1.0
            v = 18.0*(1.0-t)
            i = 5.0*(1.0- (t-0.5)**2*4)
            return (float(v), max(0.0,float(i)))
        inst = self.devs.get(sid)
        if not inst: return (0.0,0.0)
        v = inst.read_register(0x3000, 2, functioncode=0x04)
        i = inst.read_register(0x3001, 2, functioncode=0x04)
        return float(v), float(i)

    def quit(self) -> None:
        self.devs.clear()
