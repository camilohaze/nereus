"""Nereus lib module: libs/health/fta.py. Auto-added docstring to improve coverage."""
import asyncio
from typing import Dict, Any, List

class FaultTree:
    def __init__(self):
        # ejemplo simple de árbol
        self.nodes = {
            "power_loss": ["mppt_fail","bms_fail","wiring_issue"],
            "nav_loss": ["imu_fail","gnss_fail","thruster_fail"]
        }

    def analyze(self, symptoms: List[str]) -> List[str]:
        suspects = []
        for parent, children in self.nodes.items():
            if any(s in symptoms for s in children):
                suspects.append(parent)
        return suspects

async def periodic_selftest(run_fn, interval_s: int=3600, on_result=None):
    while True:
        try:
            ok = await run_fn()
            if on_result:
                await on_result(ok)
        except Exception:
            if on_result:
                await on_result(False)
        await asyncio.sleep(interval_s)
