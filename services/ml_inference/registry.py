
import json

class ModelHandle:
    def __init__(self, name="noop", version="0"):
        self.name=name; self.version=version
    def infer(self, payload: dict):
        # comportamiento real mínimo: eco del payload y metadatos
        return {"model": self.name, "version": self.version, "ok": True, "echo": payload}

def load_model(task:str="general", version:str="latest"):
    # devuelve un handle funcional sin dependencias externas
    v = "0" if version in (None,"","latest") else str(version)
    return ModelHandle(task, v)
