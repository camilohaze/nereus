
import math, json, time, os, random, pathlib
from .writer import write_track, write_geojson, write_timeseries, write_result

def run(job_id: str, route: dict, artifact_dir: str, safety: dict, ocean: dict, energy: dict, sim: dict, stop_event, geofence_bbox):
    p = pathlib.Path(artifact_dir); p.mkdir(parents=True, exist_ok=True)
    seed = sim.get('seed')
    if seed is not None:
        random.seed(seed)
    else:
        random.seed()

    wps = route['waypoints']
    speed_knots = float(energy.get('cruise_knots', 1.5))
    dt = 1.0
    t=0.0; distance_nm=0.0; energy_wh=0.0; replans=0
    latlon = []
    ts_rows = []
    current_knots = 0.1

    lat = wps[0]['y_nm']; lon = wps[0]['x_nm']
    for i in range(1, len(wps)):
        lat2 = wps[i]['y_nm']; lon2 = wps[i]['x_nm']
        seg_nm = math.hypot(lat2-lat, lon2-lon)
        if seg_nm <= 0: continue
        heading = math.atan2((lat2-lat),(lon2-lon))
        nm_per_sec = speed_knots/3600.0
        seg_time = seg_nm / nm_per_sec
        steps = int(seg_time/dt)
        for s in range(steps):
            if stop_event.is_set():
                write_result(p, job_id, "canceled", distance_nm, speed_knots, energy_wh, replans)
                return
            lon += nm_per_sec*math.cos(heading)*dt + current_knots/3600.0*0.2
            lat += nm_per_sec*math.sin(heading)*dt + current_knots/3600.0*0.1
            t += dt; distance_nm += nm_per_sec*dt
            energy_wh += 20.0*(dt/3600.0)
            latlon.append((lat,lon))
            ts_rows.append((t, lat, lon, speed_knots, current_knots))
            if geofence_bbox:
                minx,miny,maxx,maxy = geofence_bbox
                if minx <= lon <= maxx and miny <= lat <= maxy:
                    heading += 0.5
                    replans += 1
        lat,lon = lat2,lon2

    write_track(p, latlon)
    write_geojson(p, latlon)
    write_timeseries(p, ts_rows)
    write_result(p, job_id, "succeeded", distance_nm, speed_knots, energy_wh, replans)
