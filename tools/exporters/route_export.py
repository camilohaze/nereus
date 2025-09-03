from typing import Dict
import json, datetime

def to_geojson(route: Dict) -> bytes:
    fc = {"type":"FeatureCollection","features":[route]}
    return json.dumps(fc).encode('utf-8')

def to_gpx(route: Dict) -> bytes:
    coords = route['geometry']['coordinates']
    now = datetime.datetime.utcnow().isoformat()+"Z"
    gpx = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<gpx version="1.1" creator="Nereus">',
           f'<trk><name>Nereus route {now}</name><trkseg>']
    for lon,lat in coords:
        gpx.append(f'<trkpt lat="{lat}" lon="{lon}"></trkpt>')
    gpx.append('</trkseg></trk></gpx>')
    return ("\n".join(gpx)).encode('utf-8')
