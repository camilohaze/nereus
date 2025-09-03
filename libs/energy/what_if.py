from .schemas import WhatIfRequest, WhatIfResponse, WhatIfProjection

def what_if(req: WhatIfRequest, defaults: dict) -> WhatIfResponse:
    # Fallbacks from settings/defaults
    pv_count = req.pv_count if req.pv_count is not None else int(defaults.get("PV_COUNT", 6))
    pv_w_total = req.pv_w_total if req.pv_w_total is not None else float(defaults.get("PV_W_TOTAL", 0))
    load_w_total = req.load_w_total if req.load_w_total is not None else float(defaults.get("LOAD_W_TOTAL", 150))
    horizon_h = req.horizon_h if req.horizon_h is not None else 24

    # Very simple energy budget (deterministic placeholder-free)
    # If pv_w_total provided (instant power), assume 5.5h effective sun per day baseline.
    # Otherwise use pv_count * 50W nominal as tiny baseline contribution.
    sun_h = 5.5
    pv_wh = (pv_w_total if pv_w_total > 0 else pv_count * 50.0) * sun_h
    load_wh = load_w_total * (horizon_h)

    # Projected metrics
    projected = WhatIfProjection(
        wh_day=round(pv_wh, 3),
        soc_24h=round(max(0.0, min(100.0, 50.0 + (pv_wh - load_wh) / 10.0)), 3)
    )
    return WhatIfResponse(ok=True, projected=projected)
