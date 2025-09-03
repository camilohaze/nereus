
from fastapi import APIRouter, Body, UploadFile, File, HTTPException
import yaml, pathlib, base64
import cv2
from libs.vision.markers import load_cfg, detect_all, decode_b64jpg

router = APIRouter(prefix="/vision/markers", tags=["vision-markers"])

@router.get("/info")
def info():
    cfg = load_cfg()
    return {"camera": cfg.get("camera",{}), "aruco": cfg.get("aruco",{}), "apriltag": cfg.get("apriltag",{})}

@router.post("/detect_base64")
def detect_base64(body: dict = Body(...)):
    img_b64 = body.get("image_base64")
    if not img_b64: raise HTTPException(status_code=400, detail="image_base64 requerido")
    cfg = load_cfg()
    bgr = decode_b64jpg(img_b64)
    res = detect_all(bgr, cfg)
    return res

@router.post("/detect_file")
async def detect_file(file: UploadFile = File(...)):
    data = await file.read()
    import numpy as np
    arr = np.frombuffer(data, np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    cfg = load_cfg()
    res = detect_all(bgr, cfg)
    return res
