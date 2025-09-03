"""Nereus lib module: libs/comms/delta_codec.py. Auto-added docstring to improve coverage."""

import json, zlib
def delta(prev: dict, curr: dict)->dict:
    d={}
    for k,v in curr.items():
        if prev.get(k)!=v:
            d[k]=v
    return d
def semantic_compress(obj: dict)->bytes:
    slim={}
    for k,v in obj.items():
        if isinstance(v, float): slim[k]=round(v,4)
        elif isinstance(v, (int,str,bool)): slim[k]=v
    raw=json.dumps(slim, separators=(',',':')).encode('utf-8')
    return zlib.compress(raw, level=9)
