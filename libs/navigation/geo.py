"""Nereus lib module: libs/navigation/geo.py. Auto-added docstring to improve coverage."""
import math
from typing import Tuple, List, Dict, Any

R_EARTH_M = 6371000.0

def haversine_nm(a: Tuple[float,float], b: Tuple[float,float]) -> float:
    "Distancia gran círculo en millas náuticas entre (lon,lat)"
    lon1, lat1 = map(math.radians, a)
    lon2, lat2 = map(math.radians, b)
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    h = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    d = 2 * R_EARTH_M * math.asin(math.sqrt(h))
    return d / 1852.0

def bearing_deg(a: Tuple[float,float], b: Tuple[float,float]) -> float:
    lon1, lat1 = map(math.radians, a)
    lon2, lat2 = map(math.radians, b)
    dlon = lon2 - lon1
    y = math.sin(dlon) * math.cos(lat2)
    x = math.cos(lat1)*math.sin(lat2) - math.sin(lat1)*math.cos(lat2)*math.cos(dlon)
    brng = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0
    return brng

def dest_point(a: Tuple[float,float], bearing_deg_val: float, dist_nm: float) -> Tuple[float,float]:
    "Punto destino desde a con rumbo y distancia (nm)"
    lat1 = math.radians(a[1]); lon1 = math.radians(a[0])
    brng = math.radians(bearing_deg_val)
    d = dist_nm * 1852.0 / R_EARTH_M
    lat2 = math.asin(math.sin(lat1)*math.cos(d) + math.cos(lat1)*math.sin(d)*math.cos(brng))
    lon2 = lon1 + math.atan2(math.sin(brng)*math.sin(d)*math.cos(lat1),
                             math.cos(d)-math.sin(lat1)*math.sin(lat2))
    return (math.degrees(lon2), math.degrees(lat2))

def line_intersects_rect(p1, p2, rect) -> bool:
    "rect = {min_lon, min_lat, max_lon, max_lat}"
    # Cohen–Sutherland clip test simplified: check if both points are on one side; else assume intersection
    minx, miny, maxx, maxy = rect["min_lon"], rect["min_lat"], rect["max_lon"], rect["max_lat"]
    def outside(p):
        x,y = p
        code = 0
        if x < minx: code |= 1
        if x > maxx: code |= 2
        if y < miny: code |= 4
        if y > maxy: code |= 8
        return code
    c1 = outside(p1); c2 = outside(p2)
    if c1 == 0 and c2 == 0:
        # Ambos dentro → tratamos como intersección para evitar atravesar zona prohibida
        return True
    if (c1 & c2) != 0:
        # Totalmente al mismo lado → no cruza
        return False
    # Podría cruzar
    return True

def detour_around_rect(p1, p2, rect, buffer_nm=0.3) -> List[Tuple[float,float]]:
    "Retorna lista de waypoints que bordean el rectángulo con un buffer en nm."
    minx, miny, maxx, maxy = rect["min_lon"], rect["min_lat"], rect["max_lon"], rect["max_lat"]
    # Expandir rect por buffer (aprox: 1 nm ~ 1/60 grado)
    buf_deg = buffer_nm/60.0
    minx -= buf_deg; miny -= buf_deg; maxx += buf_deg; maxy += buf_deg
    # Esquinas (lon,lat)
    corners = [(minx,miny),(maxx,miny),(maxx,maxy),(minx,maxy)]
    # Elige el par de esquinas más cercano a línea
    # Probamos dos rutas: por borde "superior" y por borde "inferior"
    # WPs candidatos: pasar por dos esquinas adyacentes
    paths = [
        [corners[0], corners[1]],
        [corners[1], corners[2]],
        [corners[2], corners[3]],
        [corners[3], corners[0]],
    ]
    best = None; best_len = 1e18
    for path in paths:
        seq = [p1] + path + [p2]
        length = 0.0
        for a,b in zip(seq, seq[1:]):
            length += haversine_nm(a,b)
        if length < best_len:
            best_len = length; best = path
    return best

def coarse_path(start, goal, no_go_rects, buffer_nm=0.3):
    "Devuelve lista de waypoints desde start a goal evitando rectángulos (pueden agregarse varios desvíos)."
    path = [start, goal]
    changed = True
    # Iterar hasta que no haya más cruces
    for _ in range(8):
        if not changed:
            break
        changed = False
        new_path = [path[0]]
        for a,b in zip(path, path[1:]):
            segment_ok = True
            for rect in no_go_rects:
                if line_intersects_rect(a,b,rect):
                    # Insertar desvío
                    detour = detour_around_rect(a,b,rect, buffer_nm=buffer_nm)
                    new_path.extend(detour + [b])
                    segment_ok = False
                    changed = True
                    break
            if segment_ok:
                new_path.append(b)
        path = new_path
    # Elimina duplicados consecutivos
    cleaned = [path[0]]
    for p in path[1:]:
        if p != cleaned[-1]:
            cleaned.append(p)
    return cleaned

def path_length_nm(path: List[Tuple[float,float]]) -> float:
    return sum(haversine_nm(a,b) for a,b in zip(path, path[1:]))
