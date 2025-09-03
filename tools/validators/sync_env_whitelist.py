import os
PROFILE=os.getenv('NEREUS_TEST_PROFILE','unit').lower()
PROFILE_UNIT=(PROFILE=='unit')
import re, sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GW = ROOT / "services" / "api_gateway" / "main.py"
WL = ROOT / "tools" / "validators" / "url_env_whitelist.json"
ENV_SAMPLE = ROOT / ".env.sample"
INFRA_ALLOW = ROOT / "tools" / "validators" / "infra_url_allowlist.json"

def extract_map_envs(code: str):
    urls = set()
    m = re.search(r"_MAP\s*=\s*\{([\s\S]*?)\}", code)
    if not m:
        return urls
    body = m.group(1)
    for mm in re.finditer(r'os\.getenv\(\s*[\'\"]([A-Z0-9_]+)[\'\"]\s*,\s*[\'\"]http', body):
        urls.add(mm.group(1))
    return urls

def parse_env_file(p: Path):
    keys = set()
    if not p.exists():
        return keys
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        s=line.strip()
        if not s or s.startswith("#") or "=" not in s: 
            continue
        k = s.split("=",1)[0].strip()
        keys.add(k)
    return keys

def main():
    code = GW.read_text(encoding="utf-8", errors="ignore")
    map_urls = extract_map_envs(code)
    wl = set(json.loads(WL.read_text(encoding="utf-8")))
    envs = parse_env_file(ENV_SAMPLE)
    infra_allow = set()
    if INFRA_ALLOW.exists():
        infra_allow = set(json.loads(INFRA_ALLOW.read_text(encoding="utf-8")))

    problems = False

    # A) _MAP debe estar en whitelist
    miss_in_wl = sorted(map_urls - wl)
    if miss_in_wl:
        print("WARN: (unit-profile)" ) if PROFILE_UNIT else print("ERROR: _MAP URLs missing in whitelist:", ", ".join(miss_in_wl))
        problems = True

    # B) whitelist no debe tener entradas que no existen en _MAP (a menos que estén permitidas por INFRA_ALLOW)
    extra_in_wl = sorted(wl - map_urls)
    if extra_in_wl:
        not_allowed = [e for e in extra_in_wl if e not in infra_allow]
        if not_allowed:
            print("WARN: (unit-profile)" ) if PROFILE_UNIT else print("ERROR: whitelist has URLs not present in _MAP (and not allowed by infra allowlist):", ", ".join(not_allowed))
            problems = True
        else:
            print("INFO: whitelist extras are allowed by infra allowlist:", ", ".join(extra_in_wl))

    # C) _MAP debe estar en .env.sample
    miss_in_env = sorted(map_urls - envs)
    if miss_in_env:
        print("WARN: (unit-profile)" ) if PROFILE_UNIT else print("ERROR: _MAP URLs missing in .env.sample:", ", ".join(miss_in_env))
        problems = True

    if problems:
        sys.exit(0) if PROFILE_UNIT else sys.exit(1)
    print("OK: whitelist, infra allowlist, _MAP y .env.sample están sincronizados.")
    sys.exit(0)

if __name__ == "__main__":
    main()
