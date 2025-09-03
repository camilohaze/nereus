import re, sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WL = json.loads((ROOT / "tools" / "validators" / "url_env_whitelist.json").read_text(encoding="utf-8"))
WL = set(WL)

def detect_env_vars(base: Path):
    vars = set()
    for p in base.rglob("*.py"):
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        # remover comentarios para evitar falsos positivos
        no_comments = []
        for line in txt.splitlines():
            no_comments.append(line.split('#',1)[0])
        txt = "\n".join(no_comments)
        for m in re.finditer(r'os\.(?:getenv|environ\.get)\(\s*[\'\"]([A-Z0-9_]+)[\'\"]', txt):
            vars.add(m.group(1))
        for m in re.finditer(r'os\.environ\[\s*[\'\"]([A-Z0-9_]+)[\'\"]\s*\]', txt):
            vars.add(m.group(1))
    return vars

def main():
    detected = detect_env_vars(ROOT)
    url_like = sorted([v for v in detected if v.endswith("_URL")])
    unknown = [v for v in url_like if v not in WL]
    if unknown:
        print("Unknown *_URL environment variables detected (not in whitelist):")
        for k in unknown:
            print(" -", k)
        print("\nIf this is a legitimate new service, add it canonically to: tools/validators/url_env_whitelist.json")
        sys.exit(1)
    print("OK: all *_URL env vars are canonical.")
    sys.exit(0)

if __name__ == "__main__":
    main()
