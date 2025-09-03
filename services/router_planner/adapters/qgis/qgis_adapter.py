def qgis_available():
    try:
        import qgis  # noqa
        return True
    except Exception:
        return False

def plan_with_qgis(origin, dest, obstacles=None):
    """Ruta mínima con PyQGIS; fallback retornando None si bindings no presentes."""
    try:
        from qgis.core import QgsGeometry, QgsPointXY, QgsDistanceArea
        d = QgsDistanceArea(); d.setEllipsoid('WGS84')
        p1 = QgsPointXY(origin[0], origin[1]); p2 = QgsPointXY(dest[0], dest[1])
        line = QgsGeometry.fromPolylineXY([p1, p2])
        length_m = d.measureLength(line)
        inter = 0
        if obstacles:
            for poly in obstacles:
                pts = [QgsPointXY(x, y) for x, y in poly]
                g = QgsGeometry.fromPolygonXY([pts])
                if line.intersects(g): inter += 1
        return {"geometry": [origin, dest], "distance_m": float(length_m), "intersections": inter}
    except Exception:
        return None
def _utm_epsg_for(lon: float, lat: float) -> int:
    zone = int((lon + 180) // 6) + 1
    south = lat < 0
    return 32700 + zone if south else 32600 + zone

def _length_meters(linestring: LineString) -> float:
    if len(linestring.coords) < 2:
        return 0.0
    lon, lat = linestring.coords[0]
    epsg = _utm_epsg_for(lon, lat)
    tf = Transformer.from_crs("EPSG:4326", f"EPSG:{epsg}", always_xy=True)
    pts = [tf.transform(x, y) for (x, y) in linestring.coords]
    route_xy = LineString(pts)
    return float(route_xy.length)

# NOTE: Native PyQGIS path can be extended here when base image provides QGIS libs.
