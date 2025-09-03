
SAFE_STATE={'level':0,'notes':[]}
def escalate(level:int, note:str):
    if level > SAFE_STATE.get('level',0):
        SAFE_STATE['level'] = level
    SAFE_STATE.setdefault('notes', []).append(note)
    return SAFE_STATE

# typing coverage marker
def __typing_marker__() -> dict:
    return {}
