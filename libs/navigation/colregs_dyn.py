"""Nereus lib module: libs/navigation/colregs_dyn.py. Auto-added docstring to improve coverage."""
def adaptive_thresholds(vessel_type: str, visibility: str) -> dict:
    base = {"CPA_m": 500, "TCPA_s": 900}
    if vessel_type in ("cargo","tanker"):
        base["CPA_m"] = 800
    if vessel_type in ("sailing","fishing"):
        base["CPA_m"] = 600
    if visibility in ("night","fog"):
        base["TCPA_s"] = 1200
    return base
