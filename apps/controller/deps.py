from apps.controller.http_clients import energyd_status, healthd_status, navstack_status, autopilot_status
import os, time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict

@dataclass
class DepHealth:
    ok: bool
    last_ts_ms: int

class DepsMonitor:
    def __init__(self, hysteresis_ok_needed:int=2, hysteresis_fail_needed:int=3):
        self.h_ok = hysteresis_ok_needed
        self.h_fail = hysteresis_fail_needed
        self.counters: Dict[str,int] = {}
        self.status: Dict[str,bool] = {}

    def _flag(self, name: str, ok: bool) -> bool:
        c = self.counters.get(name, 0)
        s = self.status.get(name, False)
        if ok:
            c = min(self.h_ok, c+1)
            if c >= self.h_ok:
                s = True
        else:
            c = -min(self.h_fail, abs(c)+1)
            if abs(c) >= self.h_fail:
                s = False
        self.counters[name] = c
        self.status[name] = s
        return s

    def read_energyd(self) -> DepHealth:
        # Ejemplo simple: archivo con SOC o env var
        soc = float(os.getenv("SOC", "50"))
        ok = soc >= float(os.getenv("SOC_MIN", "25"))
        st = self._flag("energyd", ok)
        return DepHealth(ok=st, last_ts_ms=int(time.time()*1000))

    def read_healthd(self) -> DepHealth:
        ok = (Path("data/runtime/health_ok").exists() or os.getenv("HEALTH_OK","1")=="1")
        st = self._flag("healthd", ok)
        return DepHealth(ok=st, last_ts_ms=int(time.time()*1000))

    def read_navstack(self) -> DepHealth:
        ok = (Path("data/runtime/navstack_ready").exists())
        st = self._flag("navstack", ok)
        return DepHealth(ok=st, last_ts_ms=int(time.time()*1000))

    def read_autopilot(self) -> DepHealth:
        ok = (Path("data/runtime/autopilot_ready").exists())
        st = self._flag("autopilot", ok)
        return DepHealth(ok=st, last_ts_ms=int(time.time()*1000))
