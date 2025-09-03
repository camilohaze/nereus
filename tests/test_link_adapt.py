
from services.commsd.link_adapt import LinkAdapt
def test_snr_profiles():
    la = LinkAdapt("data/configs/link_adapt.yaml")
    high = la.profile_for_snr(25); assert high["retry"]==1 and high["fec"]["r"]==0
    low  = la.profile_for_snr(5);  assert low["retry"]>=3 and low["fec"]["r"]>=2
