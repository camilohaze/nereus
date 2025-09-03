from typing import Dict,Any
def voi_score(p: Dict[str,Any])->float:
    s=0.0
    s+=2.0*float(p.get('energy_risk',0.0))
    s+=2.0*float(p.get('collision_risk',0.0))
    s+=1.0*float(p.get('proximity_risk',0.0))
    s-=0.1*max(0.0,float(p.get('size_kb',1.0))-1.0)
    return s



def score(packet):
    """Valor de información para DTN: pondera criticidad, frescura y tamaño."""
    crit = float(packet.get("crit",1.0))
    age  = float(packet.get("age_s",0.0))
    size = float(packet.get("bytes",512))
    freshness = max(0.0, 1.0 - age/300.0)
    size_pen = min(1.0, size/65536.0)
    return 0.6*crit + 0.3*freshness + 0.1*(1.0-size_pen)
