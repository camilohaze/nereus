from __future__ import annotations

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import pandas as pd
import numpy as np
import yaml

@dataclass
class FeatureSpec:
    target: Optional[str]
    use: List[str]
    window_s: int = 0  # 0 → sin rolling

    @staticmethod
    def from_file(path: str) -> "FeatureSpec":
        with open(path, "r", encoding="utf-8") as f:
            obj = yaml.safe_load(f)
        target = obj.get("target")
        use = list(map(str, obj.get("features", [])))
        window_s = int(obj.get("window_s", 0) or 0)
        return FeatureSpec(target=target, use=use, window_s=window_s)

def build_features(df: pd.DataFrame, spec: FeatureSpec) -> (pd.DataFrame, Optional[pd.Series]):
    if "ts" not in df.columns:
        raise ValueError("expected 'ts' column")
    cols = [c for c in spec.use if c in df.columns]
    if not cols:
        raise ValueError("none of specified features present in dataframe")
    work = df[["ts"] + cols].copy()
    work["ts"] = pd.to_datetime(work["ts"], unit="ms", utc=True)
    work = work.set_index("ts")
    if spec.window_s and spec.window_s > 0:
        # re-sample por segundo y rolling window
        res = work.resample("1S").mean().ffill()
        roll = res.rolling(f"{spec.window_s}S", min_periods=min(3, spec.window_s))
        feats = {}
        for c in cols:
            feats[f"{c}_mean"] = roll[c].mean()
            feats[f"{c}_std"] = roll[c].std().fillna(0.0)
            feats[f"{c}_min"] = roll[c].min()
            feats[f"{c}_max"] = roll[c].max()
        X = pd.DataFrame(feats).dropna()
    else:
        X = work.copy()
    y = None
    if spec.target and spec.target in df.columns:
        y = df.set_index(pd.to_datetime(df["ts"], unit="ms", utc=True))[spec.target].reindex(X.index).dropna()
        # alinear X con y
        X = X.loc[y.index]
    X = X.reset_index(drop=True)
    if y is not None:
        y = y.reset_index(drop=True)
    return X, y
