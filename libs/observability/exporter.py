import logging, json
logging.basicConfig(level=logging.INFO,
    format='%(asctime)s %(levelname)s %(name)s - %(message)s')
def export_trace(name: str, metadata: dict|None=None):
    try:
        logging.info('[TRACE] %s %s', name, json.dumps(metadata or {}))
    except Exception:
        pass
def export_error(msg: str, critical: bool=False, **ctx):
    try:
        logging.error('[ERROR][critical=%s] %s | ctx=%s', critical, msg, json.dumps(ctx))
    except Exception:
        pass
