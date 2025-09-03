from typing import List, Dict, Any
AIS = {'cargo': {'cpa':1.0,'tcpa':900}, 'fishing': {'cpa':1.2,'tcpa':1080},
       'sailing': {'cpa':0.8,'tcpa':720}, 'default': {'cpa':1.0,'tcpa':900}}
def colregs_priority_decision(contacts: List[Dict[str,Any]], telem: Dict[str,Any]) -> Dict[str,Any]:
    if not contacts: return {'avoid':False}
    night = bool(telem.get('is_night',False)); vis = float(telem.get('visibility',1.0))
    visK = 1.0 + max(0.0,1.0-vis)*0.5
    cpaK = float(telem.get('cpaK',1.0))
    tcpaK = float(telem.get('tcpaK',1.0))
    best,score=-1,None
    for c in contacts:
        r = dict(AIS.get(c.get('type','default'),AIS['default']))
        if night: r['cpa']*=1.2; r['tcpa']*=1.2
        r['cpa']*=visK*cpaK; r['tcpa']*=visK*tcpaK
        cpa=float(c.get('cpa',1e9)); tcpa=float(c.get('tcpa',1e9))
        s = - (cpa/r['cpa']) - (tcpa/r['tcpa'])
        if s>best: best,score=s,c
    return {'avoid': best>-1.8, 'target':score}



def fuse_multi_dynamic(contacts, vis='good', hour=12):
    """Fusiona umbrales CPA/TCPA según tipo de blanco y condiciones.
    contacts: lista de dicts con {'type': 'cargo|fishing|sail|other', 'cpa':nm, 'tcpa':min}
    vis: 'good'|'poor'
    hour: 0..23
    Retorna umbrales {'cpa': nm, 'tcpa': min} más conservadores si noche/vis mala.
    """
    base = {"cpa": 500, "tcpa": 20}
    if vis=='poor' or hour<6 or hour>18:
        base = {"cpa": 800, "tcpa": 30}
    # si hay cargueros/pesqueros, sube umbrales
    if any(c.get("type") in ("cargo","fishing") for c in contacts):
        base["cpa"] += 200; base["tcpa"] += 5
    return base
