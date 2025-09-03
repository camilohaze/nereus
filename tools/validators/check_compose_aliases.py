import os, re, sys, json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
env_path = ROOT/".env.sample"
dev = ROOT/"deploy/compose.dev.yml"
prod = ROOT/"deploy/compose.prod.yml"

def read_services_and_aliases(path: Path):
    txt = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    services = set()
    aliases = set()
    in_services = False
    current_service = None
    service_indent = None
    in_networks = False
    in_nereus = False
    in_aliases = False

    for i, ln in enumerate(txt):
        if not in_services and re.match(r'^\s*services:\s*$', ln):
            in_services = True
            continue
        if in_services and re.match(r'^\S', ln):
            break
        m = re.match(r'^(\s{2})([A-Za-z0-9_\-]+):\s*$', ln)
        if m:
            current_service = m.group(2)
            service_indent = len(m.group(1))
            services.add(current_service)
            in_networks = in_nereus = in_aliases = False
            continue
        if current_service is None:
            continue
        if re.match(r'^\s{%d}networks:\s*$' % (service_indent+2), ln):
            in_networks = True
            in_nereus = in_aliases = False
            continue
        if in_networks:
            if re.match(r'^\s*\-\s*nereus\s*$', ln):
                continue
            if re.match(r'^\s{%d}nereus:\s*$' % (service_indent+4), ln):
                in_nereus = True
                in_aliases = False
                continue
        if in_nereus:
            if re.match(r'^\s{%d}aliases:\s*(\[.*\])?\s*$' % (service_indent+6), ln):
                in_aliases = True
                m_inline = re.search(r'\[(.*?)\]', ln)
                if m_inline:
                    for tok in m_inline.group(1).split(','):
                        al = tok.strip().strip('"\'')
                        if al:
                            aliases.add(al)
                continue
            m_item = re.match(r'^\s{%d}-\s+([A-Za-z0-9_\-]+)\s*$' % (service_indent+8), ln)
            if in_aliases and m_item:
                aliases.add(m_item.group(1))
                continue
    return services, aliases

services_dev, aliases_dev = read_services_and_aliases(dev)
services_prod, aliases_prod = read_services_and_aliases(prod)
services = services_dev | services_prod
aliases = aliases_dev | aliases_prod

# Cotejar hosts de *_URL
bad = []
for raw in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
    if not raw or raw.strip().startswith("#") or "=" not in raw:
        continue
    k, v = raw.split("=",1)
    k = k.strip(); v=v.strip()
    if not k.endswith("_URL") or k.startswith("DATABASE_"):
        continue
    from urllib.parse import urlparse as _u
    try:
        u = _u(v)
        host = u.hostname
        scheme = u.scheme
    except Exception:
        host, scheme = None, None
    if scheme not in {"http","https"}:
        continue
    if host and (host in {"localhost","127.0.0.1","api_gateway","ia","autopilot","sim-orchestrator-ros2"} or host.startswith("app_") or host.startswith("service_") or host in services or host in aliases):
        continue
    if host:
        bad.append({"key":k, "host":host, "value":v})

if bad:
    print(json.dumps({"missing_hosts": bad}, indent=2))
    sys.exit(1)
print("OK: compose aliases/services cover all *_URL hosts")
