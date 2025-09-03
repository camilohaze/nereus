
import json, sys
from libs.maps.constraints import load_constraints, classify_point
def route_ok(coords):
    cs = load_constraints()
    for (x,y) in coords:
        if classify_point(cs, x, y)=='NO_GO': return False
    return True
if __name__=='__main__':
    route = json.loads(sys.stdin.read())
    print(json.dumps({'ok': route_ok(route.get('coords',[]))}))
