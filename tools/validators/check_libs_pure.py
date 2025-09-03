import sys, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
libs = ROOT / "libs"
if not libs.exists():
    print("No libs/ folder found")
    sys.exit(2)

# Policy: libs cannot DEFINE endpoints; importing frameworks for adapters is allowed.
bad_routers = re.compile(r'APIRouter\s*\(|@app\.(get|post|put|delete|patch)\b')

offenders = []
for p in libs.rglob("*.py"):
    try:
        txt = p.read_text(encoding='utf-8', errors='ignore')
    except Exception:
        continue
    if bad_routers.search(txt):
        offenders.append(str(p.relative_to(ROOT)))

if offenders:
    print("Libs purity violation: endpoints/routers defined inside libs:")
    for f in offenders:
        print(f" - {f}")
    sys.exit(1)
print("OK: Libs do not define HTTP endpoints/routers.")
