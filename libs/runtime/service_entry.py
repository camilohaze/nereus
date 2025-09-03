
import os, sys, signal, time, logging

def _setup_logging():
    lvl = os.getenv("NEREUS_LOG_LEVEL","INFO").upper()
    logging.basicConfig(level=getattr(logging, lvl, logging.INFO),
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

def _signals(grace=15):
    def handler(sig, frame):
        logging.getLogger("service").info("Signal %s received, shutting down...", sig)
        time.sleep(min(grace, 3))
        sys.exit(0)
    for s in (signal.SIGINT, signal.SIGTERM):
        signal.signal(s, handler)

def run(main_callable=None, *args, **kwargs):
    """Ejecución estándar para procesos de servicios/apps.
    Si no se pasa callable, intenta usar `main` en el módulo caller.
    """
    _setup_logging(); _signals()
    if main_callable is None:
        # best effort: buscar en el módulo invocante
        frm = sys._getframe(1)
        mod = frm.f_globals
        candidate = mod.get("main") or mod.get("start") or mod.get("serve") or mod.get("boot") or mod.get("run")
        if candidate is None:
            logging.getLogger("service").warning("No main/start/serve/boot/run found; nothing to run")
            return 0
        main_callable = candidate
    return int(main_callable(*args, **kwargs) or 0)
