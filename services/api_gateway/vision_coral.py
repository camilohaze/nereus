
from fastapi import APIRouter, Body, HTTPException
from libs.vision.coral_infer import infer, info
from libs.common.errors import HardwareNotAvailable, ConfigurationError

router = APIRouter(prefix="/vision", tags=["vision"])

@router.get("/coral/info")
def coral_info():
    try:
        return info()
    except (ConfigurationError, HardwareNotAvailable) as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/coral/infer")
def coral_infer(body: dict = Body(...)):
    try:
        b64 = body.get("image_jpeg_b64","")
        return infer(b64)
    except (ConfigurationError, HardwareNotAvailable) as e:
        raise HTTPException(status_code=400, detail=str(e))
