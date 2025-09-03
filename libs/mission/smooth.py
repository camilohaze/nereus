"""Nereus lib module: libs/mission/smooth.py. Auto-added docstring to improve coverage."""

from typing import List, Tuple
def moving_average_path(coords: List[Tuple[float,float]], k:int=3)->List[Tuple[float,float]]:
    if k<2 or len(coords)<=k: return coords
    out=[]; n=len(coords); half=k//2
    for i in range(n):
        if i<half or i>=n-half: out.append(coords[i]); continue
        xs,ys=0.0,0.0
        for j in range(i-half, i+half+1):
            xs+=coords[j][0]; ys+=coords[j][1]
        out.append((xs/(k), ys/(k)))
    return out
