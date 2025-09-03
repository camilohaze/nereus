"""Nereus lib module: libs/navigation/colregs.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
import math
@dataclass
class Vessel: x:float; y:float; cog_deg:float; sog_kn:float
@dataclass
class Encounter: kind:str; action:str; cpa_nm:float; tcpa_min:float; rel_bearing_deg:float
def _angle(a): 
    a=a%360.0
    return a+360 if a<0 else a
def rel_bearing(own:Vessel, tgt:Vessel)->float:
    ang = math.degrees(math.atan2(tgt.y-own.y, tgt.x-own.x))%360.0
    rb = (ang - own.cog_deg) % 360.0
    return rb
def cpa_tcpa(own:Vessel, tgt:Vessel)->tuple:
    # posición relativa y velocidad relativa en NM/min
    vx_o = own.sog_kn*math.cos(math.radians(own.cog_deg))/60.0
    vy_o = own.sog_kn*math.sin(math.radians(own.cog_deg))/60.0
    vx_t = tgt.sog_kn*math.cos(math.radians(tgt.cog_deg))/60.0
    vy_t = tgt.sog_kn*math.sin(math.radians(tgt.cog_deg))/60.0
    rx = tgt.x-own.x; ry=tgt.y-own.y
    rvx = vx_t - vx_o; rvy = vy_t - vy_o
    rv2 = rvx*rvx+rvy*rvy
    if rv2<1e-9: return (math.hypot(rx,ry), float('inf'))
    tcpa = - (rx*rvx+ry*rvy)/rv2
    cx = rx + rvx*tcpa; cy = ry + rvy*tcpa
    return (math.hypot(cx,cy), tcpa)
def classify(own:Vessel, tgt:Vessel)->Encounter:
    rb = rel_bearing(own,tgt)
    cpa, tcpa = cpa_tcpa(own,tgt)
    # Overtaking si viene por >112.5° y <247.5° respecto proa (22.5° aleta)
    if 112.5 <= rb <= 247.5:
        act = "Mantener rumbo/velocidad si seguro; buque que alcanza maniobra y se mantiene bien a estribor."
        return Encounter("overtaking", act, cpa, tcpa, rb)
    # Head-on (proa a proa): rb ~ 0±15 o 180±15 (simplificación usando simetría de cursos)
    diff = abs(((tgt.cog_deg - own.cog_deg + 180) % 360) - 180)
    if diff < 10 and (rb<15 or rb>345):
        act = "Ambos alteran a estribor y reducen velocidad si es necesario."
        return Encounter("head_on", act, cpa, tcpa, rb)
    # Crossing: target a estribor => nosotros cedemos; a babor => seguimos con precaución
    if 0 < rb < 180:
        return Encounter("crossing_starboard", "Ceder: alterar a estribor, pasar por popa, reducir si es necesario.", cpa, tcpa, rb)
    else:
        return Encounter("crossing_port", "Stand-on: mantener rumbo/velocidad pero estar listo para maniobra de último recurso.", cpa, tcpa, rb)
