
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
import sqlite3, pathlib, os

router = APIRouter(prefix="/tiles", tags=["tiles"])
MBTILES = pathlib.Path("data/maps/mbtiles/base.mbtiles")

@router.get("/{z}/{x}/{y}.png")
def tile(z:int, x:int, y:int):
    if not MBTILES.exists():
        raise HTTPException(404, "sin mbtiles")
    try:
        con = sqlite3.connect(str(MBTILES))
        cur = con.cursor()
        # esquema estándar MBTiles
        tms_y = (1<<z) - 1 - y  # XYZ -> TMS
        cur.execute("SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?", (z,x,tms_y))
        row = cur.fetchone()
        con.close()
        if not row: raise HTTPException(404, "tile not found")
        return Response(row[0], media_type="image/png")
    except Exception as e:
        raise HTTPException(500, f"mbtiles error: {e}")
