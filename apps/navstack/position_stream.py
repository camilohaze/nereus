import asyncio
from typing import Optional, Tuple
from libs.sensors.client import subscribe_fix

_current_pos: Optional[Tuple[float,float]] = None
_current_hdg: Optional[float] = None

async def update_position_task():
    global _current_pos, _current_hdg
    async for fix in subscribe_fix():
        _current_pos = (fix.lon, fix.lat)
        _current_hdg = fix.hdg_deg if fix.hdg_deg is not None else fix.cog_deg
