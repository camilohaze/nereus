#!/usr/bin/env python3
import sys, re, pathlib
bad = []
rx = re.compile(r'@(?:app|router)\.(?:get|post|put|patch|delete)\([^)]*\)\s*\n(?:async\s+)?def\s+\w+\([^)]*\):\s*\n\s*pass\b', re.M)
for root in ('services','apps'):
    d = pathlib.Path(root)
    if not d.exists(): 
        continue
    for p in d.rglob('*.py'):
        s = p.read_text(encoding='utf-8', errors='ignore')
        if rx.search(s): bad.append(str(p))
if bad:
    print("CI FAIL: 'pass' encontrado en handlers HTTP:")
    for b in bad: print("-", b)
    sys.exit(2)
print("CI OK: sin 'pass' en handlers HTTP")
