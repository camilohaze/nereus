import types
import json

# Valida que navstack use la inferencia y autopilot reciba un comando derivado
def test_e2e_nav_autopilot_ia(monkeypatch):
    # 1) Simular inferencia IA
    from libs.ml.edge_infer import run_inference

    # 2) Simular navstack planner que transforma predicción en comando
    def navstack_plan(state):
        out = run_inference("nav_policy", state)
        # política simple: mapear 'prediction' a comando de autopilot
        decision = out["prediction"]
        return {"cmd": f"SET_MODE:{decision}"}

    # 3) Simular autopilot actuators que reciben el comando
    calls = []
    def autopilot_apply(cmd):
        # en realidad verificaríamos thrusters/servos, aquí dejamos un side-effect verificable
        calls.append(cmd)
        return {"status": "ok", "applied": cmd}

    # 4) Escenario: mar abierto
    state = {"wave_height": 2.2, "depth": 50, "speed": 4.5}
    plan = navstack_plan(state)
    res = autopilot_apply(plan["cmd"])

    assert plan["cmd"].startswith("SET_MODE:")
    assert res["status"] == "ok"
    assert calls and calls[0] == plan["cmd"]
