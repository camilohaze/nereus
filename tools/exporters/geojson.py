
import json
def export_route(coords, path):
    feat={'type':'Feature','properties':{},'geometry':{'type':'LineString','coordinates':coords}}
    with open(path,'w',encoding='utf-8') as f: json.dump({'type':'FeatureCollection','features':[feat]}, f, ensure_ascii=False, indent=2)
