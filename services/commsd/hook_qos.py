
from .qos import QoSPolicy

_policy = None
try:
    _policy = QoSPolicy()
except Exception:
    _policy = None

def _wrap():
    if _policy is None: 
        return
    import sys
    # buscar funciones conocidas en el módulo caller (main)
    caller = sys.modules.get("services.commsd.main")
    if not caller:
        return
    for fname in ("publish","send","emit"):
        fn = getattr(caller, fname, None)
        if callable(fn):
            def _mkwrap(f):
                def _wrapped(topic, payload, *a, **k):
                    try:
                        if _policy.should_send(topic):
                            return f(topic, payload, *a, **k)
                        # drop silencioso por QoS
                        return None
                    except Exception:
                        return f(topic, payload, *a, **k)
                return _wrapped
            setattr(caller, fname, _mkwrap(fn))
            break

try:
    _wrap()
except Exception:
    pass
