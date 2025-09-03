
import yaml
from .link_adapt import LinkAdapt

CFG = "data/configs/retransmit_policy.yaml"

class RetransmitPolicy:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
        self.la = LinkAdapt()

    def choose_links(self, snr_db: float, priority: str) -> list[str]:
        links = list(self.cfg.get("links", ["lte","lora"]))
        prof = self.la.profile_for_snr(snr_db)
        primary = links[0]
        copies = [primary]
        is_high = self.cfg.get("dup_on",{}).get("high_priority", True) and (self.cfg.get("priority_map",{}).get(priority,"normal")=="high")
        poor_snr = snr_db < float(self.cfg.get("dup_on",{}).get("snr_below_db", 8))
        if (is_high or poor_snr) and self.cfg.get("enabled", True):
            # añadir segundo enlace si existe y no excede max_copies
            if len(links) > 1 and len(copies) < int(self.cfg.get("max_copies",2)):
                copies.append(links[1])
        return copies
