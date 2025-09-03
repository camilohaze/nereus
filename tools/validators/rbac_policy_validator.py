
import sys, json, re, pathlib

ALLOWED_ACTIONS = {
    "mission:write","mission:read","dtn:dispatch","grib:write","hil:write"
}

def validate(path:str)->dict:
    p=pathlib.Path(path)
    pol=json.loads(p.read_text(encoding='utf-8'))
    problems=[]
    seen=set()
    for k,v in pol.items():
        if not re.match(r"^(GET|POST|PUT|PATCH|DELETE):/.+", k):
            problems.append(f"Clave inválida: {k}")
        if v not in ALLOWED_ACTIONS:
            problems.append(f"Acción no permitida: {v} en {k}")
        if k in seen:
            problems.append(f"Duplicada: {k}")
        seen.add(k)
    return {"ok": len(problems)==0, "problems": problems}

if __name__=="__main__":
    res=validate(sys.argv[1] if len(sys.argv)>1 else "data/security/path_policies.json")
    print(json.dumps(res))
