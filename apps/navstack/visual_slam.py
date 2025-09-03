
def quality_from_metrics(features:int, inliers:int, track_len:float) -> float:
    if features <= 0: return 0.0
    f = min(1.0, features/500.0)
    i = min(1.0, inliers/max(1, int(features*0.5)))
    t = min(1.0, track_len/50.0)
    # ponderación simple
    return 0.5*f + 0.3*i + 0.2*t
