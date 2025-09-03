#!/usr/bin/env python3
"""
depcheck.py (v17.0.3-fix-only-pypi)
- Escanea imports reales por unidad (apps/*, services/*).
- Ignora módulos de la stdlib y TODO lo local (apps, services, libs, tools, etc.).
- Mapea módulo->paquete pip cuando aplica.
- Opcional: --autofix añade SOLO paquetes que existan en PyPI y deduplica/normaliza requirements.txt.
- Genera depcheck_report.json por stdout.
"""
import os, sys, ast, json, re, subprocess
from pathlib import Path
from typing import Dict, Set

ROOT = Path(__file__).resolve().parents[2]

STDLIB = set("""
os sys re math json asyncio concurrent logging pathlib http urllib time random collections
subprocess signal enum dataclasses typing base64 hashlib hmac secrets zlib gzip tarfile zipfile io
functools itertools datetime statistics contextlib tempfile shutil socket ssl email struct
""".split())

# Prefijos/nombres locales a excluir SIEMPRE (no son paquetes PyPI)
LOCAL_PREFIXES = (
    "apps","services","libs","tools","deploy","tests","test","data","docs","web","frontend",
    "backend","monitoring","examples","config","configs",".", "_"
)

# Mapeo modulo -> paquete pip
MOD_TO_PKG = {
    "jwt": "PyJWT",
    "prometheus_client": "prometheus-client",
    "uvicorn": "uvicorn",
    "fastapi": "fastapi",
    "requests": "requests",
    "numpy": "numpy",
    "pydantic": "pydantic",
    "scipy": "scipy",
    "sklearn": "scikit-learn",
    "yaml": "PyYAML",
    "rtree": "Rtree",
    "shapely": "Shapely",
    "geopandas": "geopandas",
    "starlette": "starlette",
    "cv2": "opencv-python",
    "sounddevice": "sounddevice",
    "soundfile": "soundfile",
    "websockets": "websockets",
    "aiohttp": "aiohttp",
    "paho": "paho-mqtt",
    "paho.mqtt": "paho-mqtt",
    "serial": "pyserial",
    "pyserial": "pyserial",
    "cryptography": "cryptography",
    "tenacity": "tenacity",
    "dotenv": "python-dotenv",
    "python_dotenv": "python-dotenv",
    "orjson": "orjson",
    "pandas": "pandas",
    "rasterio": "rasterio",
    "pyproj": "pyproj",
    "fiona": "fiona",
    "osgeo": "gdal", # alias frecuente
}

# Versiones mínimas sugeridas
PKG_MIN = {
    "fastapi": ">=0.111",
    "uvicorn": ">=0.30",
    "prometheus-client": ">=0.16",
    "PyJWT": ">=2.8.0",
    "requests": ">=2.31",
    "numpy": ">=1.26",
    "pydantic": ">=2.6",
    "scipy": ">=1.11",
    "scikit-learn": ">=1.3",
    "PyYAML": ">=6.0",
    "Rtree": ">=1.1",
    "Shapely": ">=2.0",
    "geopandas": ">=0.14",
    "starlette": ">=0.37",
    "opencv-python": ">=4.8",
    "sounddevice": ">=0.4",
    "soundfile": ">=0.12",
    "websockets": ">=11.0",
    "aiohttp": ">=3.9",
    "paho-mqtt": ">=1.6",
    "pyserial": ">=3.5",
    "cryptography": ">=41.0",
    "tenacity": ">=8.2",
    "python-dotenv": ">=1.0",
    "orjson": ">=3.9",
    "pandas": ">=2.0",
    "rasterio": ">=1.3",
    "pyproj": ">=3.6",
    "fiona": ">=1.9",
    "gdal": ">=3.4",
}

def _norm(s: str) -> str:
    return re.sub(r'[-_]', '', (s or '')).lower()

def topmod(name: str) -> str:
    return (name or '').split('.')[0]

def is_local_name(m: str) -> bool:
    if not m: 
        return True
    m0 = topmod(m)
    if m0 in STDLIB:
        return True
    if any(m0.startswith(p) for p in LOCAL_PREFIXES):
        return True
    # si existe paquete/carpeta local con ese nombre en la raíz, también lo consideramos local
    if (ROOT / m0).exists() or (ROOT / f"{m0}.py").exists():
        return True
    return False

def gather_imports(pytext: str) -> Set[str]:
    mods=set()
    try:
        tree = ast.parse(pytext)
    except Exception:
        return mods
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                mods.add(topmod(a.name))
        elif isinstance(n, ast.ImportFrom):
            if n.module:
                mods.add(topmod(n.module))
    # filtrado: stdlib + locales
    mods = {m for m in mods if m and not is_local_name(m)}
    return mods

def parse_req_lines(txt: str) -> Dict[str,str]:
    out = {}
    for raw in (txt or '').splitlines():
        s = raw.strip()
        if not s or s.startswith('#'): 
            continue
        name = re.split(r'[<=>~! ]', s, 1)[0].strip()
        if not name: 
            continue
        key = _norm(name)
        # si aparecen duplicados, conservamos la línea "más específica"
        if key in out:
            out[key] = _prefer_spec(out[key], s)
        else:
            out[key] = s
    return out

def _prefer_spec(a: str, b: str) -> str:
    def spec(line):
        m_eq = re.search(r'==\\s*([0-9][^\\s;]+)', line)
        m_ge = re.search(r'>=\\s*([0-9][^\\s;]+)', line)
        if m_eq: return ('eq', m_eq.group(1))
        if m_ge: return ('ge', m_ge.group(1))
        return ('none', '0')
    ta, va = spec(a); tb, vb = spec(b)
    if ta == 'eq' and tb != 'eq': return a
    if tb == 'eq' and ta != 'eq': return b
    if ta == 'ge' and tb == 'ge': return a if va >= vb else b
    if ta != 'none' and tb == 'none': return a
    if tb != 'none' and ta == 'none': return b
    return a

def propose_line(pkg: str) -> str:
    spec = PKG_MIN.get(pkg, '')
    return f"{pkg}{spec}" if spec else pkg

_PYPI_NAME = re.compile(r'^[a-z0-9]([a-z0-9._-]*[a-z0-9])?$')

def pypi_exists(pkg: str, timeout_sec: int = 8) -> bool:
    """Valida si 'pkg' parece existir en PyPI.
    Estrategia:
      1) Reglas básicas de nombre (regex).
      2) Si se permite validar online (default), usar 'pip index versions <pkg>'.
         - Si el comando 'index' no existe o timeout, retornamos 'Unknown' y NO añadimos.
    """
    if not _PYPI_NAME.match(pkg):
        return False
    if os.environ.get("DEP_SKIP_PYPI","0") == "1":
        # modo offline estricto: mejor no añadir si no podemos validar
        return False
    try:
        # pip index versions retorna 0 si encuentra el paquete
        proc = subprocess.run([sys.executable,"-m","pip","index","versions",pkg],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True, timeout=timeout_sec)
        if proc.returncode == 0 and ("Available versions" in proc.stdout or "LATEST" in proc.stdout.upper()):
            return True
        # Si 'index' no existe en esta versión de pip, evitamos añadir a ciegas
        if "no such command" in proc.stderr.lower():
            return False
        return False
    except Exception:
        return False

def main():
    autofix = '--autofix' in sys.argv
    report = {}
    unresolved=set()

    for base in ('apps','services'):
        base_dir = ROOT/base
        if not base_dir.exists():
            continue
        for unit in sorted([p for p in base_dir.iterdir() if p.is_dir()]):
            name = f"{base}/{unit.name}"
            # imports efectivos
            imports=set()
            for py in unit.rglob('*.py'):
                if '/tests/' in str(py).replace('\\','/'): 
                    continue
                try:
                    imports |= gather_imports(py.read_text(encoding='utf-8', errors='ignore'))
                except Exception:
                    continue
            # mapear a pip
            pkgs=set()
            for m in sorted(imports):
                pkgs.add(MOD_TO_PKG.get(m, m))

            # requirements actual
            req_path = unit/'requirements.txt'
            req_map = parse_req_lines(req_path.read_text(encoding='utf-8') if req_path.exists() else '')
            have = set(req_map.keys())
            need = {_norm(p) for p in pkgs}

            # sets canónicos para reporte
            def canonical(key):
                for k in list(PKG_MIN.keys()) + list(MOD_TO_PKG.values()):
                    if _norm(k)==key:
                        return k
                return key

            missing_keys = sorted(list(need - have))
            extra_keys   = sorted(list(have - need))

            # Validación PyPI
            valid_add=set()
            invalid=set()
            for k in missing_keys:
                cand = canonical(k)
                if pypi_exists(cand):
                    valid_add.add(cand)
                else:
                    invalid.add(cand)

            report[name] = {
                'missing': [canonical(k) for k in missing_keys],
                'extra':   [canonical(k) for k in extra_keys],
                'will_add': sorted(valid_add),
                'skipped_unresolved': sorted(invalid),
                'requires': sorted([canonical(k) for k in have])
            }
            unresolved |= invalid

            # autofix
            if autofix and valid_add:
                for pkg in valid_add:
                    req_map[_norm(pkg)] = propose_line(pkg)
                header = "# requirements normalizado por depcheck (only-pypi)\n"
                body = '\n'.join(sorted(req_map.values(), key=lambda s: s.lower())) + '\n'
                req_path.write_text(header+body, encoding='utf-8')

    print(json.dumps(report, indent=2))
    if unresolved:
        print("\n# WARN: Paquetes NO añadidos por no validar en PyPI:", file=sys.stderr)
        for p in sorted(unresolved):
            print(f"- {p}", file=sys.stderr)

if __name__ == '__main__':
    main()
