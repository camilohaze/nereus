
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import time, pathlib

router = APIRouter(prefix="/vision/markers", tags=["vision-stream"])

def mjpeg_gen():
    img_path = pathlib.Path("data/runtime/vision/last.jpg")
    last_sent = 0.0
    while True:
        if img_path.exists():
            mtime = img_path.stat().st_mtime
            if mtime != last_sent:
                data = img_path.read_bytes()
                last_sent = mtime
                yield (b"--frame\r\n"
                       b"Content-Type: image/jpeg\r\n"
                       b"Content-Length: " + str(len(data)).encode() + b"\r\n\r\n" +
                       data + b"\r\n")
        time.sleep(0.05)

@router.get("/mjpeg")
def mjpeg():
    return StreamingResponse(mjpeg_gen(), media_type="multipart/x-mixed-replace; boundary=frame")
