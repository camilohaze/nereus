
from apps.navstack.loop_closure import LoopClosureDB
def test_loop_closure_similarity():
    db = LoopClosureDB(window=10)
    a = b'A'*300; b = b'A'*280; c = b'B'*300
    s0 = db.add_and_query(a);  # se registra 'A'
    s1 = db.add_and_query(b)   # similar a 'A'
    s2 = db.add_and_query(c)   # diferente
    assert s1 > 0.75 and s2 == 0.0
