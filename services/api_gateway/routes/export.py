from fastapi import APIRouter, Body, HTTPException
from fastapi.responses import Response
from typing import Dict
from tools.exporters.route_export import to_geojson, to_gpx

router = APIRouter(prefix="/export", tags=["export"])

@router.post("/route")
def export_route(route: Dict = Body(...), fmt: str = "gpx"):
    if fmt not in ("gpx","geojson"):
        raise HTTPException(400, "fmt must be gpx|geojson")
    data = to_gpx(route) if fmt=="gpx" else to_geojson(route)
    media = "application/gpx+xml" if fmt=="gpx" else "application/geo+json"
    fname = f"route.{fmt}"
    return Response(content=data, media_type=media, headers={"Content-Disposition": f"attachment; filename={fname}"})
