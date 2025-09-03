
from services.commsd.retransmit import RetransmitPolicy
def test_dual_links():
    rp = RetransmitPolicy("data/configs/retransmit_policy.yaml")
    # alta prioridad → dos enlaces
    links_hp = rp.choose_links(snr_db=12, priority="control")
    assert len(links_hp) >= 2
    # SNR pobre → dos enlaces
    links_poor = rp.choose_links(snr_db=5, priority="telemetry")
    assert len(links_poor) >= 2
