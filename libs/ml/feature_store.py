import os, json, hashlib
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict
import psycopg2
import numpy as np

@dataclass
class QuerySpec:
    table: str
    ts_col: str
    id_col: str
    feature_cols: List[str]
    label_col: Optional[str] = None
    where: Optional[str] = None
    limit: Optional[int] = None

class FeatureStore:
    def __init__(self, url: str = None):
        self.url = url or os.getenv("TS_URL", "postgresql://ts:ts@service_timeseriesdb:5432/tsdb")

    def _conn(self):
        return psycopg2.connect(self.url)

    @staticmethod
    def _checksum(rows: List[Tuple]) -> str:
        h = hashlib.sha256()
        for r in rows:
            h.update(json.dumps(r, default=str).encode("utf-8"))
        return h.hexdigest()

    def fetch(self, spec: QuerySpec) -> Tuple[np.ndarray, Optional[np.ndarray], Dict]:
        where = f" WHERE {spec.where}" if spec.where else ""
        limit = f" LIMIT {int(spec.limit)}" if spec.limit else ""
        feats = ",".join([f'"{c}"' for c in spec.feature_cols])
        cols = f"{feats}" + (f', "{spec.label_col}"' if spec.label_col else "")
        sql = f'SELECT {cols} FROM "{spec.table}"{where}{limit}'
        with self._conn() as c, c.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
        if not rows:
            raise RuntimeError("FeatureStore.fetch: no rows returned")
        X = np.array([list(r[:len(spec.feature_cols)]) for r in rows], dtype=float)
        y = None
        if spec.label_col:
            y = np.array([r[len(spec.feature_cols)] for r in rows], dtype=float)
        meta = {
            "rowcount": len(rows),
            "feature_cols": spec.feature_cols,
            "label_col": spec.label_col,
            "table": spec.table,
            "ts_col": spec.ts_col,
            "id_col": spec.id_col,
            "where": spec.where,
            "checksum": self._checksum(rows)
        }
        return X, y, meta
