from __future__ import annotations


import cv2, numpy as np
import yaml, pathlib, base64, json
from typing import Dict, Any, List, Tuple, Optional

def load_intrinsics(path:str)->Tuple[np.ndarray, np.ndarray]:
    d = yaml.safe_load(pathlib.Path(path).read_text(encoding="utf-8"))
    K = np.array(d["camera_matrix"], dtype=np.float32)
    D = np.array(d["dist_coeffs"], dtype=np.float32)
    return K, D

def load_extrinsics(path:str)->Tuple[np.ndarray, np.ndarray]:
    d = yaml.safe_load(pathlib.Path(path).read_text(encoding="utf-8"))
    R = np.array(d["R"], dtype=np.float32)  # 3x3
    t = np.array(d["t"], dtype=np.float32).reshape(3,1)  # 3x1
    return R, t

def _aruco_detect(bgr, K, D, conf:dict)->List[Dict[str,Any]]:
    name = conf.get("dictionary","DICT_6X6_250")
    d = cv2.aruco.getPredefinedDictionary(getattr(cv2.aruco, name))
    params = cv2.aruco.DetectorParameters_create()
    corners, ids, _ = cv2.aruco.detectMarkers(bgr, d, parameters=params)
    out=[]
    if ids is not None and len(ids)>0:
        # Tamaño por ID si está configurado
        size_default = float(conf.get("size_default_m", 0.2))
        size_map = conf.get("size_by_id", {})
        rvecs, tvecs, _obj = cv2.aruco.estimatePoseSingleMarkers(corners, size_default, K, D)
        for i, mid in enumerate(ids.flatten()):
            size = float(size_map.get(str(int(mid)), size_default))
            rvec, tvec, _ = cv2.aruco.estimatePoseSingleMarkers([corners[i]], size, K, D)
            out.append({"family":"aruco","id": int(mid), "rvec": rvec[0][0].tolist(), "tvec": tvec[0][0].tolist(), "size_m": size})
    return out

def _apriltag_detect(bgr, K, D, conf:dict)->List[Dict[str,Any]]:
    from pupil_apriltags import Detector  # runtime import
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    fx, fy, cx, cy = float(K[0,0]), float(K[1,1]), float(K[0,2]), float(K[1,2])
    fam = conf.get("family","tag36h11")
    dec = float(conf.get("decimate",1.5)); blur=float(conf.get("blur",0.0))
    th = int(conf.get("nthreads",2))
    det = Detector(families=fam, nthreads=th, quad_decimate=dec, quad_sigma=blur)
    size_default = float(conf.get("size_default_m", 0.2))
    size_map = conf.get("size_by_id", {})
    tags = det.detect(gray, estimate_tag_pose=True, camera_params=[fx, fy, cx, cy], tag_size=size_default)
    out=[]
    for t in tags:
        size = float(size_map.get(str(int(t.tag_id)), size_default))
        # Recalcular pose con tamaño específico si difiere
        if abs(size - size_default) > 1e-6:
            t = det.detect(gray, estimate_tag_pose=True, camera_params=[fx, fy, cx, cy], tag_size=size)[0]
        out.append({"family":"apriltag","id": int(t.tag_id), "tvec": t.pose_t.flatten().tolist(), "R": t.pose_R.tolist(), "size_m": size})
    return out

def detect_all(bgr, cfg:dict)->Dict[str,Any]:
    cam = cfg["camera"]
    K, D = load_intrinsics(cam["intrinsics"])
    out=[]

    if cfg.get("aruco",{}).get("enabled", False):
        out += _aruco_detect(bgr, K, D, cfg["aruco"])
    if cfg.get("apriltag",{}).get("enabled", False):
        out += _apriltag_detect(bgr, K, D, cfg["apriltag"])

    # Opcional: transformar a base_link usando extrínsecos
    if "extrinsics" in cam and cam["extrinsics"]:
        R, t = load_extrinsics(cam["extrinsics"])
        for d in out:
            if "tvec" in d:
                v = np.array(d["tvec"], dtype=np.float32).reshape(3,1)
                vb = R @ v + t
                d["tvec_base"] = vb.flatten().tolist()
    return {"detections": out}

def decode_b64jpg(b64: str):
    import io
    jpg = base64.b64decode(b64.split(",")[-1])
    arr = np.frombuffer(jpg, np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    return bgr

def load_cfg(path="data/configs/vision_markers.yaml")->dict:
    return yaml.safe_load(pathlib.Path(path).read_text(encoding="utf-8"))



import numpy as np

def detect_marker(image_bgr, family='arucoDICT_4X4_50'):
    """Detecta marcadores ArUco si cv2 está disponible; retorna centros y esquinas."""
    try:
        import cv2
    except Exception as e:
        raise ImportError("cv2 requerido para detect_marker") from e
    DICTS = {
        'arucoDICT_4X4_50': getattr(cv2.aruco, 'DICT_4X4_50', None),
        'arucoDICT_5X5_100': getattr(cv2.aruco, 'DICT_5X5_100', None)
    }
    d = DICTS.get(family)
    if d is None:
        raise ValueError("Familia ArUco no soportada")
    arucoDict = cv2.aruco.getPredefinedDictionary(d)
    arucoParams = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(arucoDict, arucoParams)
    (corners, ids, rejected) = detector.detectMarkers(image_bgr)
    results=[]
    if ids is not None:
        for c in corners:
            pts = c.reshape(-1,2)
            center = pts.mean(axis=0)
            results.append({"center": center.tolist(), "corners": pts.tolist()})
    return results

def approach_vector(camera_matrix, rvec, tvec, target_z=0.0):
    """Devuelve vector de aproximación en el marco de la cámara hacia el marcador."""
    # Aproxima: usa tvec (traslación) como vector hacia marcador
    tv = np.asarray(tvec, dtype=float).ravel()
    if tv.size>=3:
        v = -tv[:3]
        n = np.linalg.norm(v)
        return (v/n).tolist() if n>0 else [0.0,0.0,0.0]
    return [0.0,0.0,0.0]
