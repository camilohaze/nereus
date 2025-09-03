
from fastapi import APIRouter, Body
from apps.controller.maintenance_dock import enable, disable, status
router = APIRouter(prefix="/dock", tags=["maintenance-dock"])

@router.get("/status") 
def st(): return status()

@router.post("/enable") 
def en(body: dict = Body(None)): return enable(body)

@router.post("/disable") 
def di(): return disable()
