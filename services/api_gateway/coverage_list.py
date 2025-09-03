
from fastapi import APIRouter
import glob, pathlib

router = APIRouter(prefix="/coverage", tags=["coverage"])

@router.get("/list")
def list_layers():
    root = pathlib.Path("data/maps/comms")
    items = []
    for pat, kind in [("cell_coverage*.geojson","cell"), ("lte_*.geojson","cell"),
                      ("sat_visibility*.geojson","sat"), ("iridium_*.geojson","sat"),
                      ("gps_mask*.geojson","gps")]:
        for f in sorted(root.glob(pat)):
            items.append({"type": kind, "path": f"/data/maps/comms/{f.name}"})
    return {"layers": items}
