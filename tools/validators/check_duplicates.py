
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAT = re.compile(r'(?:_v\d+\b|_?\d+\b|copy|bak|old|backup)\.(?:py|ts|tsx|js|yaml|yml|sh|md|json|ini)$', re.IGNORECASE)

ALLOWLIST = {
    # Permisos explícitos (ej.: ADRs, migraciones, datasets con versión)
    r'^docs/ADRs/',
    r'^data/models/',
    r'^deploy/docker/prometheus\.yml$',   # nombre esperado
    r'^tests/',
}

def allowed(path: str) -> bool:
    return any(re.match(p, path) for p in ALLOWLIST)

bad = []
for p in ROOT.rglob('*.*'):
    rel = str(p.relative_to(ROOT)).replace('\\','/')
    # ignora caches y node_modules
    if any(seg in rel for seg in ['__pycache__','node_modules','dist','.git','.venv']):
        continue
    if PAT.search(rel) and not allowed(rel):
        bad.append(rel)

if bad:
    print("Archivos sospechosos de duplicidad:", *bad, sep="\n - ")
    sys.exit(2)

print("OK: sin duplicados sospechosos.")
