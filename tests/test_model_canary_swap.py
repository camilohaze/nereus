
from services.ia.model_manager import ModelManager
def test_canary_and_rollback():
    m = ModelManager()
    slots = m.list_slots()
    assert "nav_ai" in slots and "vision" in slots
    v = m.verify("nav_ai"); assert v["A"] and v["B"]
    cur = m.active("nav_ai")
    sw = m.canary_swap("nav_ai")
    assert sw["active"] != cur
    rb = m.rollback("nav_ai")
    assert rb["active"] == cur
