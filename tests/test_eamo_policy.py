from apps.energyd.energy_policy import EnergyPolicyManager

def test_policy_basic():
    e = EnergyPolicyManager('data/configs/energy_policies.yaml')
    d = e.decide(20, False)
    assert d.profile=='stealth'
