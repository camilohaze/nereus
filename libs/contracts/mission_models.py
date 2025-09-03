"""Nereus lib module: libs/contracts/mission_models.py. Auto-added docstring to improve coverage."""
from pydantic import BaseModel, Field, validator
from typing import List, Optional
import math

class Waypoint(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)
    eta_s: Optional[float] = Field(None, ge=0)  # ETA in seconds (optional)

class Constraints(BaseModel):
    max_depth_m: float = Field(20.0, ge=0)
    max_payload_kg: float = Field(50.0, ge=0)
    min_energy_wh: float = Field(50.0, ge=0)  # reserve
    max_leg_km: Optional[float] = Field(None, ge=0)

class MissionPlan(BaseModel):
    id: str
    waypoints: List[Waypoint]
    constraints: Constraints = Constraints()

    @validator('waypoints')
    def at_least_two(cls, v):
        if len(v) < 2:
            raise ValueError("Se requieren al menos 2 waypoints")
        return v

    def total_distance_km(self) -> float:
        def hav(lat1, lon1, lat2, lon2):
            R = 6371.0
            dlat = math.radians(lat2-lat1)
            dlon = math.radians(lon2-lon1)
            a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
            return 2*R*math.asin(math.sqrt(a))
        d = 0.0
        for i in range(len(self.waypoints)-1):
            a, b = self.waypoints[i], self.waypoints[i+1]
            d += hav(a.lat, a.lon, b.lat, b.lon)
        return d
