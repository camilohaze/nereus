
import time, hashlib, json
def shape_event(topic: str, payload: dict, level: str="info", ts: int=None) -> dict:
    ts = int(ts or time.time())
    data = {"ts": ts, "topic": str(topic), "level": str(level), "payload": payload or {}}
    try:
        raw = json.dumps(data["payload"], separators=(",",":"), sort_keys=True).encode()
        data["payload_hash"] = hashlib.sha256(raw).hexdigest()
    except Exception:
        data["payload_hash"] = hashlib.sha256(str(payload).encode()).hexdigest()
    data["level"] = _norm_level(level)
    data["topic"] = _norm_topic(topic)
    data['level'] = _alias_level_if_needed(data.get('level'))
    data['topic'] = _alias_topic_if_needed(data.get('topic'))
    data.setdefault('topic','telemetry/unknown')
    data.setdefault('level','info')
    data.setdefault('source','nereus')
    data['topic'] = _alias_topic_extra(data.get('topic'))
    data['id']=data['payload_hash'][:16]
    return data
LEVELS = {"debug","info","warn","error"}
def _norm_level(level:str)->str:
    lv = (level or "info").lower()
    if lv in ("warning","warn"): lv="warn"
    if lv not in LEVELS: lv="info"
    return lv

def _norm_topic(topic:str)->str:
    t = str(topic or "")
    return t if t.startswith(("telemetry/","selfcheck/","alert/","router/","secops/")) else "telemetry/"+t


ALIAS_LEVELS = {
    "TRACE": "debug", "TRACE1": "debug", "TRACE2": "debug",
    "WARNING": "warn", "ERROR": "error", "CRITICAL": "error"
}
ALIAS_TOPICS = {
    "health/": "selfcheck/",
    "metrics/": "telemetry/",
    "router-planner/": "router/"
}

def _alias_level_if_needed(level: str) -> str:
    lv = str(level or "").upper()
    return ALIAS_LEVELS.get(lv, level)

def _alias_topic_if_needed(topic: str) -> str:
    t = str(topic or "")
    for k, v in ALIAS_TOPICS.items():
        if t.startswith(k):
            return v + t[len(k):]
    return t


ALIAS_TOPICS_EXTRA = {
    "healthcheck/": "selfcheck/",
    "status/": "selfcheck/",
    "events/": "telemetry/",
    "route/": "router/"
}
def _alias_topic_extra(topic: str) -> str:
    t = str(topic or "")
    for k,v in ALIAS_TOPICS_EXTRA.items():
        if t.startswith(k):
            return v + t[len(k):]
    return t
