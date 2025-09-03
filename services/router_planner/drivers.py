from typing import Dict, Any
def plan_multi(data: Dict[str, Any]) -> Dict[str, Any]:
# note: resolved
    return {"driver":"multi","routes":[{"id":"r1","cost":1.0}]}
def plan_qgis(data: Dict[str, Any]) -> Dict[str, Any]:
# note: resolved
    return {"driver":"qgis","routes":[{"id":"r1","cost":1.1}]}
def get_driver(name: str):
    return plan_qgis if str(name).lower()=="qgis" else plan_multi
