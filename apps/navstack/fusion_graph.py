
class FusionGraph:
    def __init__(self, cfg: dict):
        self.nodes = set((cfg.get("nodes") or []))
        self.edges = set(tuple(e) for e in (cfg.get("edges") or []))
        self.fallback = cfg.get("fallback") or {}

    def available_nodes(self, health: dict) -> set:
        return {n for n in self.nodes if health.get(n,"OK")=="OK"}

    def propose(self, health: dict) -> list:
        alive = self.available_nodes(health)
        proposal = []
        if "gps" not in alive and "gps_missing" in self.fallback:
            proposal = self.fallback["gps_missing"]["use"]
        elif "vision" not in alive and "vision_missing" in self.fallback:
            proposal = self.fallback["vision_missing"]["use"]
        else:
            proposal = list(alive)
        return proposal
