from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[2]

import yaml, time

CFG = (BASE_DIR / "data/configs/sentinel.yaml")

def evaluate(metrics: dict) -> dict:
    """
    metrics esperados (si faltan, se ignoran con prudencia):
      energy: {"soc_pct": float}
      sea: {"sea_speed_cap": float, "speed_kn": float}
      comms: {"link_rtt_ms": float}
      security: {"active_kid_age_h": float}
    """
    cfg = yaml.safe_load(open(CFG,"r",encoding="utf-8")) or {}
    if not cfg.get("enabled", True):
        return {"enabled": False, "ok": True, "findings": []}
    ch = cfg.get("checks", {})
    ac = cfg.get("actions", {})
    findings = []

    # SOC mínimo
    soc = float(metrics.get("energy", {}).get("soc_pct", 100.0))
    if soc < float(ch.get("soc_min_pct", 15.0)):
        findings.append({"key":"energy.soc", "sev":"crit", "value": soc, "action": ac.get("on_soc_breach","slow_and_reroute")})

    # Estado del mar vs velocidad
    sea_cap = float(metrics.get("sea", {}).get("sea_speed_cap", 1e9))
    speed   = float(metrics.get("sea", {}).get("speed_kn", 0.0))
    tol = float(ch.get("max_speed_over_cap_kn", 0.5))
    if speed > sea_cap + tol:
        findings.append({"key":"sea.speed_cap", "sev":"warn", "value": speed, "cap": sea_cap, "action": ac.get("on_sea_cap_breach","reduce_speed")})

    # Latencia de enlace
    rtt = float(metrics.get("comms", {}).get("link_rtt_ms", 0.0))
    if rtt > float(ch.get("max_link_rtt_ms", 2000)):
        findings.append({"key":"comms.rtt", "sev":"warn", "value": rtt, "action": ac.get("on_link_rtt_breach","qos_harden")})

    # Edad del KID activo
    kid_age = float(metrics.get("security", {}).get("active_kid_age_h", 0.0))
    if kid_age > float(ch.get("key_kid_max_age_h", 168)):
        findings.append({"key":"security.kid_age", "sev":"info", "value": kid_age, "action": ac.get("on_key_age_breach","rotate_keys")})

    return {"enabled": True, "ok": len(findings)==0, "findings": findings, "ts": int(time.time())}
