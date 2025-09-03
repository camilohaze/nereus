#!/usr/bin/env python3
"""Create additional indexes/policies for timeseries using repo's DB client."""
import os, sys, json, yaml
from services.timeseriesd import db
from sqlalchemy import text

def main():
    cfg_path = os.environ.get("TS_INDEXES_CONFIG", "data/configs/ts_indexes.yml")
    print(f"[timeseries_migrate] using config: {cfg_path}")
    try:
        with open(cfg_path, 'r') as fh:
            cfg = yaml.safe_load(fh) or {}
    except FileNotFoundError:
        print("no config file found; nothing to do")
        return
    metrics = cfg.get('metrics', [])
    tags = cfg.get('tags', [])
    db.ensure_schema()
    db.ensure_indexes()
    with db.conn() as c:
        for m in metrics:
            print(f"creating index for metric={m}")
            c.execute(text(f"CREATE INDEX IF NOT EXISTS measurements_{m}_ts_idx ON measurements (ts) WHERE metric='{m}'"))
        for t in tags:
            # Example tag path index: using expression on tags->>'key' could be added here
            print(f"(hint) consider functional index on tags->>'{t}' if queries filter by it")
    # apply policies
    db.apply_policies()
    print("done")

if __name__ == '__main__':
    main()
