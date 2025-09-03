from services.geofence.rules_v2 import GeoRulesV2

def test_geo_rules():
    g = GeoRulesV2('data/configs/geofence_rules.yaml')
    d = g.decide(6.25, -75.56)
    assert (d.max_speed_kn is not None) or (d.action in (None,'avoid'))
