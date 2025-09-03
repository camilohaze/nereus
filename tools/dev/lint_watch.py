import time, subprocess
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
ROOT = Path("/workspace")
exts = (".py",".yaml",".yml",".json",".md",".toml",".ini",".ts",".tsx",".js",".jsx")
class H(FileSystemEventHandler):
    def __init__(self): self.t=0
    def on_any_event(self, e):
        if e.is_directory: return
        if not any(e.src_path.endswith(x) for x in exts): return
        now=time.time()
        if now-self.t<1.5: return
        self.t=now
        print("» cambios detectados → pre-commit ...", flush=True)
        subprocess.run(["pre-commit","run","--all-files"], cwd=str(ROOT), check=False)
if __name__ == "__main__":
    o=Observer(); o.schedule(H(), str(ROOT), recursive=True); o.start()
    print("lint-watch activo. Ctrl+C para salir.", flush=True)
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt:
        o.stop(); o.join()
