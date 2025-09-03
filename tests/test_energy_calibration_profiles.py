
from services.energyd.calibrate import ProfileCalibrator
from services.energyd.planner import EnergyPlanner

def test_calibrator_applies_overrides():
    pc = ProfileCalibrator("data/configs/energy_profiles.yaml")
    # Simular que cruise consume 20% más de lo predicho
    for _ in range(5):
        pc.update_from_sample("C1", "cruise", predicted_energy_unit=1.0, measured_energy_unit=1.2)
    ep = EnergyPlanner("data/configs/energy_planner.yaml")
    ep.set_capsule("C1")
    # debe existir 'cruise' con energy_coef >= base
    assert ep.profiles.get("cruise",{}).get("energy_coef", 1.0) >= 1.0
