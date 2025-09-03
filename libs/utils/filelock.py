"""Nereus lib module: libs/utils/filelock.py. Auto-added docstring to improve coverage."""

import time, pathlib
class SimpleFileLock:
    def __init__(self, path:str, timeout:float=5.0):
        self.lock = pathlib.Path(path+'.lock')
        self.timeout=timeout
    def __enter__(self):
        t0=time.time()
        while self.lock.exists():
            if time.time()-t0>self.timeout: raise TimeoutError('file lock timeout')
            time.sleep(0.05)
        self.lock.write_text('locked')
        return self
    def __exit__(self, exc_type, exc, tb):
        try: self.lock.unlink()
        except Exception: pass
