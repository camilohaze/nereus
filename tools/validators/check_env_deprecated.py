import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEPRECATED = ["NAVSTACK_URL", "PLANNER_MULTI_URL", "PLANNER_QGIS_URL", "REPORT_URL", "TIMESERIES_URL", "VAR"]

def main():
    offenders = []
    pats = [re.compile(r"os\.getenv\(\s*['\"]{}['\"]".format(k)) for k in DEPRECATED]
    pats += [re.compile(r"os\.environ\.get\(\s*['\"]{}['\"]".format(k)) for k in DEPRECATED]
    pats += [re.compile(r"os\.environ\[\s*['\"]{}['\"]\s*\]".format(k)) for k in DEPRECATED]
    for p in ROOT.rglob("*.py"):
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for k in DEPRECATED:
            if re.search(rf"os\.getenv\(\s*['\"]{k}['\"]", txt): 
                offenders.append(str(p.relative_to(ROOT)))
                break
            if re.search(rf"os\.environ\.get\(\s*['\"]{k}['\"]", txt): 
                offenders.append(str(p.relative_to(ROOT)))
                break
            if re.search(rf"os\.environ\[\s*['\"]{k}['\"]\s*\]", txt): 
                offenders.append(str(p.relative_to(ROOT)))
                break
    if offenders:
        print("Deprecated env vars found in code (must be removed):")
        for o in sorted(set(offenders)):
            print(" -", o)
        sys.exit(1)
    print("OK: no deprecated env vars found.")
if __name__ == "__main__":
    main()
