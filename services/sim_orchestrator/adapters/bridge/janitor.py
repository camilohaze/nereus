
import os, time, threading, pathlib, shutil
from sqlalchemy import text
from .db import SessionLocal

def _purge_artifacts(base_dir: str, ttl_days: int):
    if ttl_days <= 0: return
    base = pathlib.Path(base_dir)
    if not base.exists(): return
    now = time.time()
    for d in base.iterdir():
        try:
            if d.is_dir():
                age = now - d.stat().st_mtime
                if age > ttl_days*86400:
                    shutil.rmtree(d, ignore_errors=True)
        except Exception:
            pass

def _purge_db(ttl_jobs_days: int, ttl_jti_hours: int):
    db = SessionLocal()
    try:
        if ttl_jti_hours>0:
            cutoff = int(time.time()) - ttl_jti_hours*3600
            db.execute(text("DELETE FROM token_jti WHERE created_at < :c"), {"c": cutoff})
        if ttl_jobs_days>0:
            cutoff = int(time.time()) - ttl_jobs_days*86400
            db.execute(text("DELETE FROM jobs WHERE CAST(strftime('%s', created_at) AS INTEGER) < :c"), {"c": cutoff})
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()

class Janitor:
    def __init__(self, base_dir: str, interval_s: int = 3600):
        self.base_dir = base_dir
        self.interval_s = interval_s
        self.ttl_art = int(os.getenv('JANITOR_ARTIFACT_TTL_DAYS','7'))
        self.ttl_jobs = int(os.getenv('JANITOR_JOBS_TTL_DAYS','30'))
        self.ttl_jti  = int(os.getenv('JANITOR_JTI_TTL_HOURS','48'))
        self._stop = threading.Event()
        self._th = threading.Thread(target=self._run, daemon=True)
    def start(self):
        self._th.start()
    def stop(self):
        self._stop.set()
    def _run(self):
        while not self._stop.is_set():
            try:
                _purge_artifacts(self.base_dir, self.ttl_art)
                _purge_db(self.ttl_jobs, self.ttl_jti)
            except Exception:
                pass
            self._stop.wait(self.interval_s)
