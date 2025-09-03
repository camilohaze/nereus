
def wrap_ok(data=None): 
    return {"ok": True, "data": data if data is not None else {}, "error": None}
def wrap_err(msg: str, code: int=None, data=None):
    out = {"ok": False, "error": str(msg)}
    if code is not None: out["code"] = int(code)
    if data is not None: out["data"] = data
    out['message']=out['error']; out.setdefault('code', 400 if not out.get('ok', False) else 200)
    return out