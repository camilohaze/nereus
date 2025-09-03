# Delta-encoding naive for JSON dicts: only send changed keys.
def diff(prev: dict, curr: dict):
    changed = {}
    for k,v in curr.items():
        if k not in prev or prev[k]!=v:
            changed[k]=v
    return changed
