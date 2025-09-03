
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROUTES_DIR = ROOT / "services" / "api_gateway" / "routes"

route_rx = re.compile(r'@router\.(get|post|put|delete|patch)\(\s*["\']([^"\']+)["\']', re.I)
prefix_rx = re.compile(r'APIRouter\([^)]*prefix\s*=\s*["\']([^"\']+)["\']', re.I|re.S)

def test_routes_unique():
    seen = {}
    dups = []
    for py in ROUTES_DIR.glob("*.py"):
        txt = py.read_text(encoding="utf-8", errors="ignore")
        m = prefix_rx.search(txt)
        prefix = m.group(1) if m else ""
        for m in route_rx.finditer(txt):
            method, path = m.group(1).upper(), m.group(2)
            key = f"{method} {prefix}{path}"
            if key in seen:
                dups.append((key, str(py.relative_to(ROOT)), seen[key]))
            else:
                seen[key] = str(py.relative_to(ROOT))
    assert not dups, f"Rutas duplicadas: {dups}"
