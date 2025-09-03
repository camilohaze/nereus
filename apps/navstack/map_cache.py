
import sqlite3, os
class MBTiles:
    def __init__(self, path:str):
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        self.conn = sqlite3.connect(path)
    def get_tile(self, z:int, x:int, y:int) -> bytes|None:
        cur = self.conn.cursor()
        cur.execute("SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?",(z,x,y))
        row = cur.fetchone()
        return row[0] if row else None
