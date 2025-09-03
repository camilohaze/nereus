
import json, pathlib
ROOT = pathlib.Path(".")
OUT  = pathlib.Path("docs/OPS/reports/assets_check.json")

def exists_any(pat):
    return any(ROOT.glob(pat))

def main():
    report = {
        "mbtiles": ROOT.joinpath("data/maps/mbtiles/base.mbtiles").exists(),
        "geofences": exists_any("data/maps/geofences/*.geojson"),
        "coverage_cell": exists_any("data/maps/comms/cell_*.geojson"),
        "coverage_sat": exists_any("data/maps/comms/*sat*.geojson") or exists_any("data/maps/comms/iridium_*.geojson"),
        "gps_mask": exists_any("data/maps/comms/gps_*.geojson"),
        "comms_yaml": ROOT.joinpath("data/configs/comms.yaml").exists(),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
