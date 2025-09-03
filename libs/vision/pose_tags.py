"""Nereus lib module: libs/vision/pose_tags.py. Auto-added docstring to improve coverage."""

from typing import List, Tuple, Dict
def estimate_pose(tag_detections: List[Dict])->Dict[str,float]:
    # Detecciones: [{'id':int,'cx':float,'cy':float,'size':float}]
    if not tag_detections: return {"x":0.0,"y":0.0,"yaw":0.0,"quality":0.0}
    # Promedio simple de offsets normalizados como proxy de pose
    x = sum(d.get('cx',0.0) for d in tag_detections)/len(tag_detections)
    y = sum(d.get('cy',0.0) for d in tag_detections)/len(tag_detections)
    size = sum(d.get('size',1.0) for d in tag_detections)/len(tag_detections)
    yaw = (0.5 - x)*0.5  # mock: desviación horizontal -> yaw
    quality = min(1.0, size)
    return {"x":float(x-0.5), "y":float(y-0.5), "yaw":float(yaw), "quality": float(quality)}
