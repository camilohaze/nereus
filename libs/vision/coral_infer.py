from __future__ import annotations

"""Nereus lib module: libs/vision/coral_infer.py. Auto-added docstring to improve coverage."""

import os, base64, io
from typing import Dict, List, Tuple
from PIL import Image
from libs.common.errors import HardwareNotAvailable, ConfigurationError

CFG_PATH = "data/configs/vision_coral.yaml"

def _cfg()->dict:
    try:
        import yaml  # type: ignore
        return yaml.safe_load(open(CFG_PATH, "r", encoding="utf-8"))
    except Exception as e:
        raise ConfigurationError(f"Config Coral inválida: {e}")

def _labels(path:str)->List[str]:
    try:
        return [l.strip() for l in open(path, "r", encoding="utf-8").read().splitlines() if l.strip()]
    except Exception as e:
        raise ConfigurationError(f"Labels Coral inválidas: {e}")

def _try_coral(model_path:str):
    from pycoral.utils.edgetpu import make_interpreter  # type: ignore
    import tflite_runtime.interpreter as tflite  # noqa: F401
    inter = make_interpreter(model_path); inter.allocate_tensors(); return inter

def _try_tflite_cpu(model_path:str):
    import tflite_runtime.interpreter as tflite  # type: ignore
    inter = tflite.Interpreter(model_path=model_path); inter.allocate_tensors(); return inter

def _preprocess(img: Image.Image, size: Tuple[int,int])->Image.Image:
    return img.convert("RGB").resize(size)

def _infer_with_interpreter(inter, img: Image.Image, score_th: float, max_det: int, labels: List[str]):
    from pycoral.adapters import common, detect
    input_size = common.input_size(inter)
    common.set_input(inter, _preprocess(img, input_size))
    inter.invoke()
    dets = detect.get_objects(inter, score_threshold=score_th)[:max_det]
    w, h = input_size
    out=[]
    for d in dets:
        x1 = max(0.0, d.bbox.xmin / w); y1 = max(0.0, d.bbox.ymin / h)
        x2 = min(1.0, (d.bbox.xmin + d.bbox.width) / w)
        y2 = min(1.0, (d.bbox.ymin + d.bbox.height) / h)
        label = labels[d.id] if d.id < len(labels) else f"id_{d.id}"
        out.append({"label": label, "score": float(d.score), "bbox": [x1,y1,x2,y2]})
    return out

def info()->dict:
    c=_cfg()
    has_coral=False
    try:
        from pycoral.utils.edgetpu import list_edge_tpus  # type: ignore
        has_coral=bool(list_edge_tpus())
    except Exception:
        has_coral=False
    return {"config": c, "has_coral": has_coral}

def infer(image_jpeg_b64: str) -> Dict:
    c=_cfg()
    model=c.get("model"); labels_path=c.get("labels")
    th=float(c.get("score_threshold", 0.3)); backend=str(c.get("backend","auto")).lower()
    labels=_labels(labels_path)
    img_bytes = base64.b64decode(image_jpeg_b64.encode("utf-8"))
    img = Image.open(io.BytesIO(img_bytes))

    inter=None; engine=None
    try:
        if backend in ("auto","coral"):
            inter=_try_coral(model); engine="coral"
    except Exception as e:
        if backend=="coral":
            raise HardwareNotAvailable(f"Coral no disponible: {e}")
    if inter is None:
        if backend in ("auto","cpu"):
            try:
                inter=_try_tflite_cpu(model); engine="cpu"
            except Exception as e:
                raise HardwareNotAvailable(f"TFLite CPU no disponible: {e}")
    if inter is None:
        raise HardwareNotAvailable("No hay motor de inferencia disponible (coral/cpu)")

    dets=_infer_with_interpreter(inter, img, th, int(c.get("max_detections",50)), labels)
    return {"engine": engine, "detections": dets, "bytes": len(img_bytes)}
