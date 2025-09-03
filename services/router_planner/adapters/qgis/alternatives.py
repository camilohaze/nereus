def pick_topk_routes(routes, k=5, key=lambda r: r.get("score", 0.0)):
    return sorted(routes, key=key, reverse=True)[:k]
