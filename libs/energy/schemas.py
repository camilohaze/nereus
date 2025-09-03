from pydantic import BaseModel, Field, ConfigDict
from typing import Any, Dict, Optional

class WhatIfRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    pv_count: Optional[int] = Field(default=None)
    pv_w_total: Optional[float] = Field(default=None)
    load_w_total: Optional[float] = Field(default=None)
    horizon_h: Optional[int] = Field(default=None)
    params: Optional[Dict[str, Any]] = Field(default=None)

class WhatIfProjection(BaseModel):
    wh_day: float = 0.0
    soc_24h: float = 0.0

class WhatIfResponse(BaseModel):
    ok: bool = True
    projected: WhatIfProjection
    reason: Optional[str] = None
