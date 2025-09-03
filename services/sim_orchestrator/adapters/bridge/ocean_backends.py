
import os, csv
from .ocean_cache import OceanCache
_cache = OceanCache()
def validate_csv(layers: dict):
    for name, path in layers.items():
        if not os.path.exists(path): raise ValueError(f"CSV layer '{name}' not found: {path}")
        _cache.read_csv_header(path)
def validate_qgis(layers: dict):
    try:
        import qgis  # type: ignore
    except Exception as e:
        raise RuntimeError("QGIS SDK not available")
    for name, path in layers.items():
        if not os.path.exists(path): raise ValueError(f"QGIS layer '{name}' not found: {path}")
