
import os, json, math, glob, yaml
CFG = "data/configs/slam_loop.yaml"

def _capsule_dir(capsule_id:str, template:str)->str:
    # de "data/slam/{capsule}/loop_db.json" -> "data/slam/C1"
    base = template.split("{capsule}")[0].rstrip("/")
    tail = template.split("{capsule}")[1].lstrip("/")
    # construir con carpeta por cápsula
    folder = f"{base}/{capsule_id}"
    return folder

class CapsuleLoopRotate:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
        self.tpl = self.cfg.get("path_template","data/slam/{capsule}/loop_db.json")
        rot = self.cfg.get("rotation",{})
        self.max_files = int(rot.get("max_files_per_capsule",3))
        self.max_items = int(rot.get("max_items_per_file",50))
        comp = self.cfg.get("compaction",{})
        self.compact_enabled = bool(comp.get("enabled", True))
        self.keep_ratio = float(comp.get("keep_ratio",0.6))

    def _list_files(self, capsule_id:str)->list[str]:
        folder = _capsule_dir(capsule_id, self.tpl)
        os.makedirs(folder, exist_ok=True)
        files = sorted(glob.glob(os.path.join(folder, "loop_db_*.json")))
        if not files:
            files = [os.path.join(folder, "loop_db_0001.json")]
        return files

    def _ensure_tail(self, capsule_id:str)->str:
        files = self._list_files(capsule_id)
        return files[-1]

    def append(self, capsule_id:str, h:str, n:int):
        cur = self._ensure_tail(capsule_id)
        items = []
        if os.path.exists(cur):
            try:
                items = json.load(open(cur,"r",encoding="utf-8")).get("items", [])
            except Exception:
                items = []
        items.append([h,int(n)])
        # rotación si excede
        if len(items) > self.max_items:
            # compactar archivo actual antes de rotar (opcional)
            if self.compact_enabled and len(items) > 2:
                keep = max(1, int(len(items)*self.keep_ratio))
                items = items[-keep:]
            # guardar archivo rotado y crear uno nuevo
            json.dump({"items": items}, open(cur,"w",encoding="utf-8"), indent=2, ensure_ascii=False)
            # crear nuevo tail
            folder = os.path.dirname(cur)
            # calcular siguiente índice
            idx = 1
            try:
                idx = int(os.path.basename(cur).split("_")[-1].split(".")[0])
            except Exception:
                idx = 1
            nxt = os.path.join(folder, f"loop_db_{idx+1:04d}.json")
            json.dump({"items": []}, open(nxt,"w",encoding="utf-8"), indent=2, ensure_ascii=False)
            # controlar número máximo de archivos
            files = self._list_files(capsule_id)
            if len(files) > self.max_files:
                # eliminar más antiguos
                for old in files[:-self.max_files]:
                    try: os.remove(old)
                    except: pass
            return
        # guardar normal
        json.dump({"items": items}, open(cur,"w",encoding="utf-8"), indent=2, ensure_ascii=False)
