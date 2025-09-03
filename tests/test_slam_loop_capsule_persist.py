
from apps.navstack.loop_closure import LoopClosureDB
from apps.navstack.loop_store_capsule import CapsuleLoopStore

def test_capsule_persist_paths():
    cls = CapsuleLoopStore()
    s1 = cls.store_for("C1"); s2 = cls.store_for("C3")
    db = LoopClosureDB(window=10)
    a = b'A'*300; b = b'A'*280
    ha, na = db.bow_hash(a); s1.append(ha, na); s1.save()
    hb, nb = db.bow_hash(b); s2.append(hb, nb); s2.save()
    # deberían existir dos archivos distintos
    assert "C1" in s1.path and "C3" in s2.path
