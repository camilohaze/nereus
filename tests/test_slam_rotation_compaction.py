
import os, json, glob
from apps.navstack.loop_closure import LoopClosureDB
from apps.navstack.loop_rotate import CapsuleLoopRotate, _capsule_dir

def test_rotation_compaction():
    rot = CapsuleLoopRotate("data/configs/slam_loop.yaml")
    cap = "C2"
    folder = _capsule_dir(cap, rot.tpl)
    # limpiar previo
    if os.path.exists(folder):
        for f in glob.glob(os.path.join(folder,"loop_db_*.json")):
            os.remove(f)
    db = LoopClosureDB(window=10)
    a = b'A'*300
    # insertar más de max_items* (para forzar rotación)
    for i in range(rot.max_items + 10):
        h,n = db.bow_hash(a)
        rot.append(cap, h, n)
    files = sorted(glob.glob(os.path.join(folder,"loop_db_*.json")))
    assert len(files) <= rot.max_files and len(files) >= 1
