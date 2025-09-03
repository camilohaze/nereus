
import json
import sys
import argparse
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
import numpy as np
import pickle

from libs.ml.registry import save_model

DATA_DIR = Path("data/logs")
MODEL_DIR = Path("models")

def extract_features_and_labels(file_path):
    features, labels = [], []
    with open(file_path) as f:
        for line in f:
            try:
                entry = json.loads(line)
                x = entry.get("input", {})
                y = entry.get("label", None)
                if y is not None:
                    features.append([x.get("wave_height", 0), x.get("depth", 0), x.get("speed", 0)])
                    labels.append(y)
            except json.JSONDecodeError:
                continue
    return features, labels

def train_task_model(task, env):
    logs = sorted(DATA_DIR.glob(f"{task}_{env}_*.jsonl"))
    if not logs:
        print(f"No logs for {task} in {env}")
        return

    X, y = [], []
    for log in logs:
        fx, fy = extract_features_and_labels(log)
        X.extend(fx)
        y.extend(fy)

    if not X or not y:
        print("No data found.")
        return

    clf = RandomForestClassifier(n_estimators=10)
    clf.fit(X, y)

    model_name = f"{task}_{env}"
    save_model(model_name, clf)
    print(f"Trained and saved model: {model_name}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("task", help="Nombre de la tarea (e.g., nav_policy)")
    parser.add_argument("--env", default="costa", help="Entorno (default=costa)")
    args = parser.parse_args()

    train_task_model(args.task, args.env)
