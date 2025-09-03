from __future__ import annotations

#!/usr/bin/env python3
import os, sys, json, time
from pathlib import Path
import argparse
import pandas as pd

from libs.ai.dataset import load_timeseries_http, load_timeseries_pg
from libs.ai.features import FeatureSpec, build_features
from libs.ai.model import ModelSpec, train_model
from libs.ai.registry import ModelRegistry, ModelCard

def _load_ts(stream: str, start: int|None, end: int|None):
    ts_url = os.getenv("TS_URL","").strip()
    if ts_url.startswith("http://") or ts_url.startswith("https://"):
        return load_timeseries_http(ts_url, stream, start_ts=start, end_ts=end)
    elif ts_url.startswith("postgres://") or ts_url.startswith("postgresql://"):
        table = os.getenv("TS_TABLE","telemetry")
        return load_timeseries_pg(ts_url, table, stream, start_ts=start, end_ts=end)
    raise SystemExit("TIMESERIES_URL no configurada")

def cmd_ml_train(args):
    df = _load_ts(args.stream, args.start, args.end)
    spec = FeatureSpec.from_file(args.features)
    X, y = build_features(df, spec)
    if y is None:
        raise SystemExit("FeatureSpec.target requerido para entrenamiento")
    ms = ModelSpec(name=args.name, task=args.task, params=json.loads(args.params or "{}"))
    model, metrics = train_model(ms, X, y)
    reg = ModelRegistry(os.getenv("MODEL_REGISTRY_DIR","/models"))
    version = args.version or time.strftime("%Y%m%d%H%M%S")
    card = ModelCard(name=args.name, version=version, task=args.task, created_ts=int(time.time()*1000), metrics=metrics, features={"use": spec.use, "window_s": spec.window_s, "target": spec.target})
    reg.write(args.name, version, model, card)
    print(json.dumps({"name": args.name, "version": version, "metrics": metrics}, ensure_ascii=False))

def main():
    p = argparse.ArgumentParser(prog="nereus")
    sub = p.add_subparsers(dest="cmd")

    t = sub.add_parser("ml:train")
    t.add_argument("--name", required=True)
    t.add_argument("--task", required=True, choices=["classification","regression"])
    t.add_argument("--stream", required=True)
    t.add_argument("--features", required=True, help="ruta a data/configs/features.yml")
    t.add_argument("--start", type=int, default=None)
    t.add_argument("--end", type=int, default=None)
    t.add_argument("--version", default=None)
    t.add_argument("--params", default="{}", help="JSON con hiperparámetros")
    t.set_defaults(func=cmd_ml_train)

    args = p.parse_args()
    if not hasattr(args, "func"):
        p.print_help(); return 1
    return args.func(args)

if __name__ == "__main__":
    sys.exit(main() or 0)
