
from fastapi import APIRouter, Body
from libs.navigation.policy_multi import fuse_multi_dynamic
router = APIRouter(prefix="/nav", tags=["nav"])
@router.post("/colregs_dynamic")
def colregs_dyn(body: dict = Body(...)):
    return fuse_multi_dynamic(body.get("own",{}), body.get("contacts",[]), body.get("context",{}))
