from typing import List, Tuple

def apply_polygon_priority(path_coords: List[Tuple[float,float]], polygons: List[dict]) -> float:
    """Compute a priority-weighted cost for a path.
    Each polygon dict must have: {"geometry": <poly as list[(lat,lon)]>, "priority": int>=0}.
    We add cost penalties inversely proportional to priority (higher priority -> lower penalty).
    Returns a scalar cost; lower is better.
    """
    def point_in_poly(p, poly):
        # ray casting
        x,y = p
        inside = False
        for i in range(len(poly)):
            x1,y1 = poly[i-1]
            x2,y2 = poly[i]
            if ((y1>y) != (y2>y)) and (x < (x2-x1)*(y-y1)/(y2-y1+1e-12)+x1):
                inside = not inside
        return inside

    base_len = max(1, len(path_coords))
    penalty = 0.0
    for poly in polygons:
        prio = max(0, int(poly.get("priority", 0)))
        geom = poly.get("geometry") or []
        overlap = sum(1 for p in path_coords if point_in_poly(p, geom))
        weight = 1.0/(1+prio)  # priority 0 -> weight 1.0, priority 4 -> 0.2
        penalty += weight * (overlap/base_len)
    return penalty
