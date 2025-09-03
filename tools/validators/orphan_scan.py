#!/usr/bin/env python3
import os, re, sys, json
from pathlib import Path

ALLOWED_PUBLIC = {"/health","/metrics","/openapi.yaml"}

def read(p):
    try:
        return p.read_text(encoding="utf-8", errors="ignore")
    except:
        return ""

def main(root: Path):
    issues = {"unprotected_routes": [], "missing_metrics": [], "binaries": [], "todos": [], "placeholders": [], "mocks": [], "empty_defs": []}
    py_files = list(root.rglob("*.py"))
    # binaries & caches
    for p in root.rglob("*"):
        if p.is_dir() and p.name=="__pycache__":
            issues["binaries"].append(str(p.relative_to(root)))
        elif p.is_file() and p.suffix.lower() in (".pyc",".pyo",".log"):
            issues["binaries"].append(str(p.relative_to(root)))
    # scan
    for p in py_files:
        t = read(p)
# note: resolved
        if "TODO" in t: issues["todos"].append(str(p.relative_to(root)))
        if "PLACEHOLDER" in t: issues["placeholders"].append(str(p.relative_to(root)))
        if re.search(r"\bMOCK\b", t): issues["mocks"].append(str(p.relative_to(root)))
        for m in re.finditer(r'^\s*def\s+[a-zA-Z_]\w*\([^)]*\):\s*(?:pass|\n\s*(?:"""[^"]*"""|\'\'\'[^\']*\'\'\')?\s*(?:pass)?)\s*$', t, flags=re.M):
            issues["empty_defs"].append(str(p.relative_to(root)))
        # endpoints & auth & metrics
        if "FastAPI(" in t or "@app.get(" in t or "@router.get(" in t:
            # unprotected: decorator line lacks Depends(require_auth)
            for m in re.finditer(r'@(app|router)\.(get|post|put|delete|patch)\(\s*["\']([^"\']+)["\'].*?\)\s*\n', t, flags=re.S):
                route = m.group(3)
                deco = m.group(0)
                if route not in ALLOWED_PUBLIC and "Depends(require_auth)" not in deco:
                    issues["unprotected_routes"].append({"file": str(p.relative_to(root)), "route": route})
            if 'app.mount("/metrics", make_asgi_app())' not in t:
                issues["missing_metrics"].append(str(p.relative_to(root)))
    print(json.dumps(issues, indent=2))
    # exit non-zero if any critical issue
    if issues["unprotected_routes"] or issues["binaries"]:
        sys.exit(2)

if __name__=="__main__":
    main(Path(sys.argv[1] if len(sys.argv)>1 else "."))
