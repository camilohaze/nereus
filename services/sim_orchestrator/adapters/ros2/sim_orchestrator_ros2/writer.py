
import pathlib, json
def write_track(p: pathlib.Path, latlon):
    (p/"track.csv").write_text("lat,lon\n"+"\n".join([f"{lat},{lon}" for (lat,lon) in latlon]), encoding="utf-8")
def write_geojson(p: pathlib.Path, latlon):
    coords = [[lon,lat] for (lat,lon) in latlon]
    obj = {"type":"FeatureCollection","features":[{"type":"Feature","geometry":{"type":"LineString","coordinates":coords}}]}
    (p/"track.geojson").write_text(json.dumps(obj), encoding="utf-8")
def write_timeseries(p: pathlib.Path, rows):
    (p/"timeseries.csv").write_text("t,lat,lon,speed_knots,current_knots\n"+"\n".join(["{:.1f},{:.6f},{:.6f},{:.2f},{:.2f}".format(*r) for r in rows]), encoding="utf-8")
def write_result(p: pathlib.Path, job_id: str, state: str, distance_nm: float, cruise_knots: float, energy_wh: float, replans: int):
    eta_h = distance_nm / cruise_knots if cruise_knots>0 else None
    obj = {"job_id": job_id, "state": state, "distance_nm": round(distance_nm,3), "cruise_knots": cruise_knots, "eta_h": round(eta_h,2) if eta_h else None, "energy_wh": round(energy_wh,2), "replans": replans}
    (p/"result.json").write_text(json.dumps(obj, indent=2), encoding="utf-8")
