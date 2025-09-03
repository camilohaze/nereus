
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
import requests, os

router = APIRouter(prefix="/reports", tags=["reports"])
REPORT_SVC = os.environ.get("REPORT_SERVICE_URL", "http://report_service:8080")

@router.get("/list")
def list_reports():
    try:
        r = requests.get(f"{REPORT_SVC}/report/list", timeout=3)
        return JSONResponse(status_code=r.status_code, content=r.json())
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")

@router.get("/html/{name}", response_class=HTMLResponse)
def html_report(name: str):
    try:
        r = requests.get(f"{REPORT_SVC}/report/html/{name}", timeout=5)
        return HTMLResponse(status_code=r.status_code, content=r.text)
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")


from fastapi.responses import Response

@router.get("/html_download/{name}")
def html_download(name: str):
    try:
        r = requests.get(f"{REPORT_SVC}/report/html/{name}", timeout=5)
        # reenviar con header de attachment
        return Response(content=r.text, media_type="text/html", headers={"Content-Disposition": f"attachment; filename={name}.html"} , status_code=r.status_code)
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")


@router.get("/rollup")
def rollup():
    try:
        r = requests.get(f"{REPORT_SVC}/report/rollup", timeout=4)
        return JSONResponse(status_code=r.status_code, content=r.json())
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")

@router.get("/rollup_html", response_class=HTMLResponse)
def rollup_html():
    try:
        r = requests.get(f"{REPORT_SVC}/report/rollup_html", timeout=5)
        return HTMLResponse(status_code=r.status_code, content=r.text)
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")


@router.get("/history_months")
def history_months():
    try:
        r = requests.get(f"{REPORT_SVC}/report/history_months", timeout=4)
        return JSONResponse(status_code=r.status_code, content=r.json())
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")

@router.get("/history_month/{ym}")
def history_month(ym: str):
    try:
        r = requests.get(f"{REPORT_SVC}/report/history_month/{ym}", timeout=5)
        return JSONResponse(status_code=r.status_code, content=r.json())
    except Exception as e:
        raise HTTPException(503, f"report_service no disponible: {e}")
