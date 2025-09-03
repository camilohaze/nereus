
import logging, json, sys, os, time
class JsonFormatter(logging.Formatter):
    def format(self, record):
        d={"ts": int(time.time()), "lvl": record.levelname, "msg": record.getMessage(), "logger": record.name}
        for k in ("job_id","trace_id"):
            if hasattr(record, k): d[k]=getattr(record,k)
        if record.exc_info: d["exc"]=self.formatException(record.exc_info)
        return json.dumps(d, ensure_ascii=False)
def setup_logging():
    lvl=os.getenv("LOG_LEVEL","INFO").upper()
    h=logging.StreamHandler(sys.stdout); h.setFormatter(JsonFormatter())
    root=logging.getLogger(); root.setLevel(lvl); root.handlers.clear(); root.addHandler(h)
    logging.getLogger("uvicorn.access").setLevel(os.getenv("LOG_UVICORN","WARNING").upper())
    return root
