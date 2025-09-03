from pydantic import BaseModel, Field, conlist, confloat, field_validator

from pydantic import BaseModel, Field, field_validator, ConfigDict, conint, confloat
from typing import List, Optional, Dict, Any

class Waypoint(BaseModel):
    @field_validator('x_nm','y_nm')
    @classmethod
    def validate_lonlat(cls,v,info):
        name=info.field_name
        if name=='x_nm' and not (-180.0<=v<=180.0):
            raise ValueError('x_nm (lon) fuera de rango [-180,180]')
        if name=='y_nm' and not (-90.0<=v<=90.0):
            raise ValueError('y_nm (lat) fuera de rango [-90,90]')
        return v
    x_nm: float = Field(..., description="Longitud en millas náuticas")
    y_nm: float = Field(..., description="Latitud en millas náuticas")

class Route(BaseModel):
    waypoints: List[Waypoint] = Field(..., min_length=2)
    @field_validator("waypoints")
    @classmethod
    def _min_two(cls, v):
        if len(v) < 2: raise ValueError("route requires at least 2 waypoints")
        return v
    model_config = ConfigDict(json_schema_extra={
        "examples": [{
            "waypoints": [{"x_nm": 0.0, "y_nm": 0.0}, {"x_nm": 10.0, "y_nm": 2.0}, {"x_nm": 18.0, "y_nm": 5.0}]
        }]
    })

class OceanConfig(BaseModel):
    source: str = Field(default="qgis", description="qgis (requerido)")
    layers: Dict[str, str] = Field(default_factory=dict, description="Nombre->ruta de capa")
    model_config = ConfigDict(json_schema_extra={"examples":[{"source":"qgis","layers":{"currents":"data/currents.csv"}}]})

class EnergyConfig(BaseModel):
    panels: conint(ge=0, le=12) = 6
    mppt: conint(ge=0, le=12) = 6
    bus_limit_w: confloat(ge=50.0, le=2000.0) = 300.0
    cruise_knots: confloat(ge=0.1, le=6.0) = 1.5

class SafetyConfig(BaseModel):
    @field_validator('max_payload_kg','max_depth_m')
    @classmethod
    def validate_hard_rules(cls,v,info):
        if info.field_name=='max_payload_kg' and v>50.0:
            raise ValueError('max_payload_kg excede 50 kg')
        if info.field_name=='max_depth_m' and v>20.0:
            raise ValueError('max_depth_m excede 20 m')
        return v
    max_payload_kg: confloat(ge=0, le=200.0) = 50.0
    max_depth_m: confloat(ge=1.0, le=50.0) = 20.0
    geofence_file: Optional[str] = None
    geofence_bbox: Optional[list] = None
    model_config = ConfigDict(json_schema_extra={"examples":[{"max_payload_kg":50,"max_depth_m":20}]})

class SimConfig(BaseModel):
    time_dilation: confloat(ge=0.1, le=20.0) = 1.0
    fault_loss_gnss_pct: confloat(ge=0, le=100) = 0.0
    seed: Optional[int] = None

class JobRequest(BaseModel):
    route: Route
    sea_state: conint(ge=0, le=9) = 2
    energy: EnergyConfig = EnergyConfig()
    safety: SafetyConfig = SafetyConfig()
    ocean: OceanConfig = OceanConfig()
    sim: SimConfig = SimConfig()
    model_config = ConfigDict(extra="forbid", json_schema_extra={
        "examples":[{
            "route":{"waypoints":[{"x_nm":0.0,"y_nm":0.0},{"x_nm":5.0,"y_nm":1.2}]},
            "sea_state":2,
            "energy":{"panels":6,"mppt":6,"bus_limit_w":300.0,"cruise_knots":1.5},
            "safety":{"max_payload_kg":50,"max_depth_m":20},
            "ocean":{"source":"csv","layers":{"currents":"data/currents.csv"}},
            "sim":{"time_dilation":1.0,"fault_loss_gnss_pct":0.0}
        }]
    })

class JobStatus(BaseModel):
    id: str
    state: str
    note: str = ""
    artifacts: List[str] = []
    extra: Dict[str, Any] = {}
