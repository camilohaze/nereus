import json
from pathlib import Path

SCHEMAS = Path(__file__).parent / "schemas"

def load_schema(name: str) -> dict:
    p = SCHEMAS / name
    if not p.exists():
        raise FileNotFoundError(f"Schema not found: {name}")
    return json.loads(p.read_text(encoding="utf-8"))

def validate_json(instance: dict, schema: dict) -> tuple[bool, list[str]]:
    # Minimal validator (covers required, type, numeric bounds for this project)
    errors = []
    def _type_ok(val, typ):
        if typ == "string": return isinstance(val, str)
        if typ == "number": return isinstance(val, (int,float))
        if typ == "object": return isinstance(val, dict)
        if typ == "array": return isinstance(val, list)
        if isinstance(typ, list): return any(_type_ok(val, t) for t in typ)
        return True

    def _validate(inst, sch, path="$"):
        if "type" in sch and not _type_ok(inst, sch["type"]):
            errors.append(f"{path}: expected {sch['type']}")
        if sch.get("type") == "object":
            req = sch.get("required", [])
            for r in req:
                if not isinstance(inst, dict) or r not in inst:
                    errors.append(f"{path}.{r}: required")
            props = sch.get("properties", {})
            if isinstance(inst, dict):
                for k,v in inst.items():
                    if k in props:
                        _validate(v, props[k], f"{path}.{k}")
        if sch.get("type") == "array":
            it = sch.get("items", {})
            if "minItems" in sch and isinstance(inst, list) and len(inst) < sch["minItems"]:
                errors.append(f"{path}: minItems {sch['minItems']}")
            if isinstance(inst, list):
                for i,el in enumerate(inst):
                    _validate(el, it, f"{path}[{i}]")
        if sch.get("type") == "number":
            if "maximum" in sch and isinstance(inst, (int,float)) and inst > sch["maximum"]:
                errors.append(f"{path}: > maximum {sch['maximum']}")
            if "minimum" in sch and isinstance(inst, (int,float)) and inst < sch["minimum"]:
                errors.append(f"{path}: < minimum {sch['minimum']}")
    _validate(instance, schema, "$")
    return (len(errors)==0, errors)
