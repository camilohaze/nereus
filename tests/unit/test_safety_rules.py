import pytest
from libs.safety.rules import enforce_all, Enclavamientos, SafetyViolation

def test_enforce_ok():
    enforce_all(10.0, 5.0, Enclavamientos(True, True, True))

def test_enforce_payload_violation():
    with pytest.raises(SafetyViolation):
        enforce_all(60.0, 0.0, Enclavamientos(True, True, True))

def test_enforce_depth_violation():
    with pytest.raises(SafetyViolation):
        enforce_all(10.0, 25.0, Enclavamientos(True, True, True))

def test_enforce_enclavamiento_violation():
    with pytest.raises(SafetyViolation):
        enforce_all(10.0, 0.0, Enclavamientos(False, True, True))
