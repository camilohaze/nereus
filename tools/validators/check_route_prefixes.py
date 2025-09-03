import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
forbid = re.compile(r'["\']/v[0-9]+/')

SKIP_DIRS = {'tools', 'tests', 'docs', '.github'}

offenders = []
for p in ROOT.rglob('*.py'):
    parts = set(p.relative_to(ROOT).parts)
    if parts & SKIP_DIRS:
        continue
    try:
        txt = p.read_text(encoding='utf-8', errors='ignore')
    except Exception:
        continue
    if forbid.search(txt):
        offenders.append(str(p.relative_to(ROOT)))

if offenders:
    print("Found versioned prefixes in code (forbidden).")
    for f in offenders:
        print(f" - {f}")
    sys.exit(1)
print("OK: No versioned route prefixes found.")
