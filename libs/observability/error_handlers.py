import logging
def setup_std_logging(name: str):
    logging.basicConfig(level=logging.INFO,
        format='%(asctime)s %(levelname)s %(name)s - %(message)s')
    logger = logging.getLogger(name)
    return logger
def safe_call(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception:
        logging.exception('Unhandled exception in %s', fn.__name__)
        raise
