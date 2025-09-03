from libs.ml.drift import drift_status
def test_drift_levels():
    ref = [i for i in range(100)]
    cur = [i*1.1 for i in range(100)]
    st = drift_status(ref, cur, 10)
    assert st["level"] in ("low","medium","high")
