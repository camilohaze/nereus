from services.commsd.policy import CommsPolicy

def test_comms_apply():
    c = CommsPolicy('data/configs/comms_policy.yaml')
    b = c.apply('telemetry/pose', b'{}', 'telemetry')
    assert 'payload' in b and b['link'] in ('lte','lora','vhf')
