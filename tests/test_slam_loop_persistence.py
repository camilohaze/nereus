
from apps.navstack.loop_closure import LoopClosureDB
from apps.navstack.loop_store import LoopStore

def test_loop_persist(tmp_path="."):
    store_path = "data/slam/loop_db.json"
    ls = LoopStore(store_path, 10)
    ls.load()
    db = LoopClosureDB(window=10)
    a = b'A'*300; b = b'A'*280
    # ingresa 'A'
    ha, na = db.bow_hash(a); ls.append(ha, na); ls.save()
    # re-carga y compara con 'b'
    ls2 = LoopStore(store_path, 10); ls2.load()
    hb, nb = db.bow_hash(b)
    s = ls2.best_similarity(hb, nb)
    assert s > 0.75
