from __future__ import annotations

"""Nereus lib module: libs/energy/oring.py. Auto-added docstring to improve coverage."""

def choose_source(domain_cfg: dict, avail: dict)->str:
    # domain_cfg: {priority:[...]}  avail: {src: watts_available}
    for src in domain_cfg.get("priority", []):
        if avail.get(src, 0.0) > 1.0:  # umbral mínimo 1W
            return src
    return "battery"
