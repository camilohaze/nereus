import argparse, sys, time, json
from urllib.parse import urljoin
import requests

def check(session, name, url, expect_code=200, must_contain=None, insecure=False, timeout=12):
    try:
        r = session.get(url, verify=not insecure, timeout=timeout, allow_redirects=True)
        ok = r.status_code == expect_code and (must_contain is None or (must_contain in r.text))
        return ok, r.status_code, (r.text[:200] if not ok else None)
    except Exception as e:
        return False, 0, str(e)


def check_ws(url, insecure=False, timeout=8):
    try:
        import asyncio, ssl
        import websockets  # pip install websockets
        async def run():
            ssl_ctx = None
            if insecure:
                ssl_ctx = ssl.create_default_context()
                ssl_ctx.check_hostname = False
                ssl_ctx.verify_mode = ssl.CERT_NONE
            async with websockets.connect(url.replace('https://','wss://'), ssl=ssl_ctx, close_timeout=1, ping_interval=None) as ws:
                return True
        return asyncio.get_event_loop().run_until_complete(run())
    except ImportError:
        print("[SKIP] websockets no instalado; omitiendo check WS")
        return True
    except Exception as e:
        print(f"[FAIL] WS {url}: {e}")
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", required=True)
    ap.add_argument("--port", default="443")
    ap.add_argument("--insecure", action="store_true")
    ap.add_argument("--timeout", type=int, default=12)
    args = ap.parse_args()
    base = f"https://{args.domain}:{args.port}"
    sess = requests.Session()
    checks = [
        ("UI root", f"{base}/", 200, "html"),
        ("Swagger UI", f"{base}/api/docs", 200, "Swagger UI"),
        ("GeoFence active", f"{base}/api/geofence/active", 200, "geojson"),
        ("OTA state", f"{base}/api/ota/state", 200, "slot"),
        ("Replay timeline", f"{base}/api/replay/timeline", 200, "events"),
    ]
    fail = 0


    # Energy schedule
    s_payload = {"telem":{"soc":0.7,"wh_avail":1200,"local_hour":11},"loads":{"payload_job":200,"cpu_job":150}}
    r = sess.post(f"{base}/api/energy/schedule", json=s_payload, verify=not args.insecure, timeout=args.timeout)
    if r.status_code==200 and '"plan"' in r.text:
        print("[OK]   Scheduler plan")
    else:
        print(f"[FAIL] Scheduler plan ({r.status_code}) {r.text[:120]}")
        fail += 1

    # Planner ETA/Energy (route body only, params as query)
    route = {"type":"Feature","geometry":{"type":"LineString","coordinates":[[-75.58,6.24],[-75.5,6.5]]},"properties":{}}
    r = sess.post(f"{base}/api/planner/eta_energy?v_kn=1.4&start_hour_local=12", json=route, verify=not args.insecure, timeout=args.timeout)
    if r.status_code==200 and '"eta_h"' in r.text:
        print("[OK]   ETA/Energy")
    else:
        print(f"[FAIL] ETA/Energy ({r.status_code}) {r.text[:120]}")
        fail += 1

    # WebSocket telemetry
    ws_ok = check_ws(f"{base}/api/ws/telem", insecure=args.insecure)
    if ws_ok:
        print(f"[OK]   WS {base}/api/ws/telem")
    else:
        print(f"[FAIL] WS {base}/api/ws/telem")
        fail += 1

    # Export route GPX/GeoJSON
    route = {"type":"Feature","geometry":{"type":"LineString","coordinates":[[-75.58,6.24],[-75.5,6.5]]},"properties":{}}
    r = sess.post(f"{base}/api/export/route?fmt=gpx", json=route, verify=not args.insecure, timeout=args.timeout)
    if r.status_code==200 and "application/gpx+xml" in r.headers.get("Content-Type",""):
        print("[OK]   Export GPX")
    else:
        print(f"[FAIL] Export GPX ({r.status_code}) {r.headers.get('Content-Type')}")
        fail += 1
    r = sess.post(f"{base}/api/export/route?fmt=geojson", json=route, verify=not args.insecure, timeout=args.timeout)
    if r.status_code==200 and "application/geo+json" in r.headers.get("Content-Type",""):
        print("[OK]   Export GeoJSON")
    else:
        print(f"[FAIL] Export GeoJSON ({r.status_code}) {r.headers.get('Content-Type')}")
        fail += 1

    for name,url,code,contains in checks:
        ok, rc, info = check(sess, name, url, code, contains, insecure=args.insecure, timeout=args.timeout)
        if ok:
            print(f"[OK]   {name} {url} ({rc})")
        else:
            print(f"[FAIL] {name} {url} ({rc}) :: {info}")
            fail += 1
    sys.exit(1 if fail else 0)

if __name__ == "__main__":
    main()
