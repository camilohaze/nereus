from __future__ import annotations

from typing import Any, Dict, Iterable, Tuple, Union, Optional

# v1 path: image-based marker bearing/range -> heading/throttle
from libs.vision.markers import detect_marker, approach_vector
# v2 path: tag-pose (AprilTag/ArUco) -> body-frame velocity commands
from libs.vision.pose_tags import estimate_pose

def docking_step_image(image: Optional[bytes]=None, hint_id: Optional[int]=None, own_heading: float=0.0) -> Dict[str, Any]:
    """Compat v1: usa una imagen + pista de ID de marcador.    Devuelve sugerencia de heading y throttle.    """
    det = detect_marker(image, hint_id=hint_id)
    if not det:
        return {'ok': False, 'reason': 'no-marker'}
    dx, dy = approach_vector(det['bearing_deg'], det['range_m'])
    new_heading = own_heading + det['bearing_deg']
    throttle = 0.4 if det['range_m'] > 4.0 else 0.15 if det['range_m'] > 2.0 else 0.0
    return {
        'ok': True,
        'mode': 'image',
        'target_id': det.get('id'),
        'new_heading': new_heading,
        'throttle': throttle,
        'approach_vec': (dx, dy),
        'quality': det.get('quality', 0.0)
    }

def docking_step_pose(detections: Any, target: Tuple[float,float,float]=(0.0,0.0,0.0)) -> Dict[str, Any]:
    """Compat v2: usa detecciones de tags para estimar pose y generar comandos de velocidad cuerpo.    target = (x,y,yaw) relativo al marco del tag.    """
    pose = estimate_pose(detections)
    ex, ey, eyaw = target[0]-pose['x'], target[1]-pose['y'], target[2]-pose['yaw']
    cmd_vx, cmd_vy, cmd_wz = 0.5*ex, 0.5*ey, 0.8*eyaw
    return {
        "ok": True,
        "mode": "pose",
        "pose": pose,
        "cmd": {"vx": cmd_vx, "vy": cmd_vy, "wz": cmd_wz}
    }

def docking_step(*args, **kwargs) -> Dict[str, Any]:
    """Despachador unificado.    - Si recibe 'image' o el primer argumento es bytes -> v1 (image)    - Si recibe 'detections' o el primer argumento es iterable/dict -> v2 (pose)    """
    if 'image' in kwargs or (args and isinstance(args[0], (bytes, bytearray))):
        return docking_step_image(*args, **kwargs)
    if 'detections' in kwargs or (args and isinstance(args[0], (list, tuple, dict))):
        return docking_step_pose(*args, **kwargs)
    # fallback: intenta v2 y si falla v1
    try:
        return docking_step_pose(*args, **kwargs)
    except Exception:
        return docking_step_image(*args, **kwargs)
