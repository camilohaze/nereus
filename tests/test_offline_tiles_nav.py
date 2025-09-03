
from apps.navstack.map_cache import MBTiles
def test_tiles():
    m = MBTiles("data/maps/sample.mbtiles")
    t = m.get_tile(0,0,0)
    assert t is not None and len(t)>0
