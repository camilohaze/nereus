
import logging, json, sys, os, time
class JsonFormatter(logging.Formatter):
    def format(self, record):
        d={"ts": int(time.time()), "lvl": record.levelname, "msg": record.getMessage(), "logger": record.name}
        if hasattr(record,"job_id"): d["job_id"]=record.job_id
        return json.dumps(d, ensure_ascii=False)
def setup_logging():
    lvl=os.getenv("LOG_LEVEL","INFO").upper()
    h=logging.StreamHandler(sys.stdout); h.setFormatter(JsonFormatter())
    root=logging.getLogger(); root.setLevel(lvl); root.handlers.clear(); root.addHandler(h)
    return root
