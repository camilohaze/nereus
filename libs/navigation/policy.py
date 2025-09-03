
from .cpa import Contact, cpa_tcpa, starboard_evasion
from .colregs_full import Vessel, rel_bearing, classify_encounter, recommended_action

def fuse_policies(state: dict, contact: dict|None) -> dict:
    """Devuelve acción de rumbo unificada {new_cog, reason} combinando CPA/TCPA y COLREGs.
    - Prioriza CPA < 0.3 NM y TCPA < 15 min.
    - Si no hay riesgo CPA, usa clasificación COLREGs.
    """
    if not contact:
        return {"new_cog": state.get('heading',0.0), "reason": "no-contacts"}
    own = Contact(x=state.get('x',0.0), y=state.get('y',0.0), vx=state.get('speed_kn',0.0), vy=0.0)
    tgt = Contact(x=contact.get('x',0.0), y=contact.get('y',0.0), vx=contact.get('vx',0.0), vy=contact.get('vy',0.0))
    d, t = cpa_tcpa(own, tgt)
    if d < 0.3 and t < 0.25:  # 15 min
        return {"new_cog": starboard_evasion(state.get('heading',0.0), 18.0), "reason": "CPA/TCPA"}
    # COLREGs
    ov = Vessel(x=state.get('x',0.0), y=state.get('y',0.0), cog=state.get('heading',0.0), sog=state.get('speed_kn',0.0))
    tv = Vessel(x=contact.get('x',0.0), y=contact.get('y',0.0), cog=contact.get('cog',0.0), sog=contact.get('sog',0.0))
    from .colregs_full import rel_bearing, classify_encounter, recommended_action
    rb = rel_bearing(ov, tv)
    kind = classify_encounter(rb)
    act = recommended_action(kind, ov.cog)
    return {"new_cog": act["new_cog"], "reason": f"COLREGs:{kind}"}
