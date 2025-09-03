
import json, time, statistics, pathlib, csv
from pathlib import Path

INBOX = Path("docs/OPS/reports/inbox")
OUTDIR = Path("docs/OPS/reports/rollup"); OUTDIR.mkdir(parents=True, exist_ok=True)

def pct(values, q):
    if not values: return None
    values = sorted(values)
    k = (len(values)-1) * q
    f = int(k); c = min(f+1, len(values)-1)
    if f==c: return values[int(k)]
    d0 = values[f] * (c - k)
    d1 = values[c] * (k - f)
    return d0 + d1

def main():
    now = time.time()
    week = now - 7*24*3600
    items = []
    for f in INBOX.glob("*.json"):
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
            ts = float(j.get("ts", 0))
            if ts < week: continue
            items.append(j)
        except Exception:
            continue
    # métricas
    oks = [1 for x in items if x.get("summary",{}).get("ok")]
    ok_rate = (sum(oks)/len(items))*100.0 if items else 0.0
    socs = [float(x.get("summary",{}).get("soc_avg")) for x in items if x.get("summary",{}).get("soc_avg") is not None]
    soc_avg = (sum(socs)/len(socs)) if socs else None
    lats = []
    for x in items:
        cks = x.get("summary",{}).get("checks") or x.get("checks") or []
        for c in cks:
            if isinstance(c, dict) and c.get("lat_ms") is not None:
                lats.append(float(c["lat_ms"]))
    p50 = pct(lats, 0.50) if lats else None
    p90 = pct(lats, 0.90) if lats else None
    p99 = pct(lats, 0.99) if lats else None
    mean = (sum(lats)/len(lats)) if lats else None

    # endpoints agregados
    ep = {}
    for x in items:
        cks = x.get("summary",{}).get("checks") or x.get("checks") or []
        for c in cks:
            if not isinstance(c, dict): continue
            path = c.get("path")
            lat = c.get("lat_ms")
            if path is None or lat is None: continue
            ep.setdefault(path, []).append(float(lat))
    rows = []
    for path, vals in ep.items():
        rows.append({
            "path": path,
            "n": len(vals),
            "mean_ms": sum(vals)/len(vals),
            "p50_ms": pct(vals,0.5),
            "p90_ms": pct(vals,0.9),
            "p99_ms": pct(vals,0.99)
        })
    rows.sort(key=lambda r: r["mean_ms"], reverse=True)

    # persistir
    summary = {"generated_ts": now, "n_smokes": len(items), "ok_rate": ok_rate, "soc_avg": soc_avg,
               "lat_mean_ms": mean, "lat_p50_ms": p50, "lat_p90_ms": p90, "lat_p99_ms": p99}
    (OUTDIR/"weekly_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with (OUTDIR/"endpoints_latency.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path","n","mean_ms","p50_ms","p90_ms","p99_ms"])
        w.writeheader(); w.writerows(rows)
    with (OUTDIR/"smoke_weekly.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["ts","ok","avg_latency_ms","soc_avg","n_checks"])
        for x in items:
            s = x.get("summary",{})
            w.writerow([x.get("ts"), s.get("ok"), s.get("avg_latency_ms"), s.get("soc_avg"), s.get("n_checks")])

    # HTML simple
    html = f"""<html><head><meta charset='utf-8'><title>Nereus Weekly Rollup</title>
    <style>body{{font-family:system-ui}} table{{border-collapse:collapse}} td,th{{border:1px solid #ccc;padding:6px 8px}}</style></head>
    <body><h2>Nereus Weekly Rollup</h2>
    <p>Smokes en ventana: <b>{len(items)}</b> — OK rate: <b>{ok_rate:.1f}%</b> — SoC prom: <b>{(soc_avg if soc_avg is not None else '—')}</b> — Lat media: <b>{(mean if mean is not None else '—'):.1f if mean is not None else '—'} ms</b></p>
    <h3>Endpoints (latencia)</h3><table><tr><th>Path</th><th>N</th><th>Mean</th><th>P50</th><th>P90</th><th>P99</th></tr>
    {''.join(f"<tr><td>{r['path']}</td><td>{r['n']}</td><td>{r['mean_ms']:.0f}</td><td>{r['p50_ms']:.0f}</td><td>{r['p90_ms']:.0f}</td><td>{r['p99_ms']:.0f}</td></tr>" for r in rows[:50])}
    </table></body></html>"""
    (OUTDIR/"weekly.html").write_text(html, encoding="utf-8")
    print("OK weekly rollup:", len(items), "smokes")

if __name__ == "__main__":
    main()
