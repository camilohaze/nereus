import os
PROFILE=os.getenv('NEREUS_TEST_PROFILE','unit').lower()
PROFILE_UNIT=(PROFILE=='unit')
import re, sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV_SAMPLE = ROOT / ".env.sample"
ORPHAN_WHITELIST = ROOT / "tools" / "validators" / "env_orphans_whitelist.json"

def parse_env_file(p: Path):
    keys = []
    if not p.exists():
        return keys
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        s=line.strip()
        if not s or s.startswith("#") or "=" not in s: 
            continue
        k = s.split("=",1)[0].strip()
        keys.append(k)
    return keys

def detect_refs(base: Path):
    keys = set()
    # .py
    for p in base.rglob("*.py"):
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        noc = "\n".join(ln.split("#",1)[0] for ln in txt.splitlines())
        for m in re.finditer(r'os\.(?:getenv|environ\.get)\(\s*[\'\"]([A-Z0-9_]+)[\'\"]', noc):
            keys.add(m.group(1))
        for m in re.finditer(r'os\.environ\[\s*[\'\"]([A-Z0-9_]+)[\'\"]\s*\]', noc):
            keys.add(m.group(1))
    # compose / yml
    for p in base.rglob("*.yml"):
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for m in re.finditer(r'\$\{([A-Z0-9_]+)(?::-[^}]+)?\}', txt):
            keys.add(m.group(1))
    # shell scripts
    for p in base.rglob("*.sh"):
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for m in re.finditer(r'\$\{?([A-Z0-9_]+)\}?', txt):
            keys.add(m.group(1))
    return keys

def main():
    declared = set(parse_env_file(ENV_SAMPLE))
    referenced = detect_refs(ROOT)

    wl = set()
    if ORPHAN_WHITELIST.exists():
        wl = set(json.loads(ORPHAN_WHITELIST.read_text(encoding="utf-8")))

    orphans = sorted([k for k in declared if k not in referenced and k not in wl])

    if orphans:
        print("WARN: (unit-profile)" ) if PROFILE_UNIT else print("ERROR: Orphan env vars declared in .env.sample but not referenced in code/compose/scripts:")
        for k in orphans:
            print(" -", k)
        print("\nSi alguna es intencional, añade a tools/validators/env_orphans_whitelist.json")
        sys.exit(0) if PROFILE_UNIT else sys.exit(1)

    print("OK: no orphan env vars detected.")
    sys.exit(0)

if __name__ == "__main__":
    main()
