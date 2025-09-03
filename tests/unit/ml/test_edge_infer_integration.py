from libs.ml.edge_infer import run_inference

def test_run_inference_shapes():
    out1 = run_inference("nav_policy", {"wave_height": 2.0, "depth": 30, "speed": 4.0})
    assert "prediction" in out1 and "env" in out1

    out2 = run_inference("nav_policy", [0.5, 25, 5.0])
    assert "prediction" in out2
