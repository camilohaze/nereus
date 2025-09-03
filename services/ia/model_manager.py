
import json, os, hashlib, shutil, time
CFG = "data/configs/model_manager.json"
MANIFEST = "data/models/models_manifest.json"

class ModelManager:
    def __init__(self, cfg_path=CFG, manifest_path=MANIFEST):
        self.cfg = json.load(open(cfg_path,"r",encoding="utf-8"))
        self.manifest_path = manifest_path
        self.manifest = json.load(open(manifest_path,"r",encoding="utf-8"))

    def _sha256_file(self, path):
        h = hashlib.sha256()
        with open(path,"rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()

    def list_slots(self):
        return list(self.manifest.get("slots",{}).keys())

    def verify(self, slot):
        info = self.manifest["slots"][slot]
        ok = {}
        for k in ("A","B"):
            p = info[k]["path"]; want = info[k]["sha256"]
            got = self._sha256_file(p)
            ok[k] = (want == got)
        return ok

    def active(self, slot):
        return self.manifest["slots"][slot]["active"]

    def activate(self, slot, target):
        assert target in ("A","B")
        self.manifest["slots"][slot]["active"] = target
        json.dump(self.manifest, open(self.manifest_path,"w",encoding="utf-8"), indent=2)
        return {"slot": slot, "active": target}

    def canary_swap(self, slot):
        cur = self.active(slot)
        nxt = "B" if cur=="A" else "A"
        return self.activate(slot, nxt)

    def rollback(self, slot):
        cur = self.active(slot)
        prev = "B" if cur=="A" else "A"
        return self.activate(slot, prev)
