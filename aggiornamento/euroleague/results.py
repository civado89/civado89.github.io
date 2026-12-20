import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
import json,os,re
from collections import defaultdict
EL=dl('el')
def rnd_name(g):
    n=(g['group']['name'] or '').replace('Group ','').strip().upper()
    return n
def results(sc):
    sd=f'{EL}/{sc}'; games=json.load(open(sd+'/games.json')); std=json.load(open(sd+'/standings.json'))
    R={}
    for ph in ('RS','TS'):
        if ph in std:
            groups=defaultdict(list)
            for t in std[ph]['teams']: groups[t['g'] or ''].append([t['c'],t['w'],t['l'],t['pf'],t['pa'],t['pos']])
            R[ph.lower()]=[[g,sorted(v,key=lambda x:x[5])] for g,v in sorted(groups.items())]
    played=[g for g in games if g['home']['score'] is not None and g.get('status')=='result']
    def gl(g): return [g['date'][:10],g['home']['code'],g['home']['score'],g['away']['code'],g['away']['score']]
    # play-in
    pi=[g for g in played if g['phaseType']['code']=='PI']
    if pi: R['pi']=[gl(g) for g in sorted(pi,key=lambda g:g['date'])]
    # playoffs: series per group
    po=defaultdict(list)
    for g in played:
        if g['phaseType']['code']=='PO':
            k=rnd_name(g)
            if k=='FIRST ROUND FINAL': k='FIRST ROUND'
            k=re.sub(r'\s+(\d+|[A-D])$','',k) if not re.fullmatch(r'[A-D]',k) else 'QUARTI'
            po[(k,frozenset((g['home']['code'],g['away']['code'])))].append(g)
    ser=[]
    for k,gs in po.items():
        gs.sort(key=lambda g:g['date'])
        teams=[]
        for g in gs:
            for c in (g['home']['code'],g['away']['code']):
                if c not in teams: teams.append(c)
        if len(teams)!=2: continue
        w={c:0 for c in teams}
        for g in gs: w[g['home']['code'] if g['home']['score']>g['away']['score'] else g['away']['code']]+=1
        stage=k[0].replace('PLAYOFF','QUARTI').replace('QUARTERFINAL','QUARTI')
        stage={'FIRST ROUND':'PRIMO TURNO','SEMIFINAL':'SEMIFINALI','FINAL':'FINALE','QUARTI':'QUARTI','FIRST ROUND FINAL':'PRIMO TURNO'}.get(stage,stage)
        pts={c:0 for c in teams}
        for g in gs: pts[g['home']['code']]+=g['home']['score']; pts[g['away']['code']]+=g['away']['score']
        win=max(teams,key=lambda c:(w[c],pts[c]))
        ser.append([stage,teams[0],w[teams[0]],teams[1],w[teams[1]],[gl(g) for g in gs],win])
    order={'PRIMO TURNO':0,'QUARTI':1,'SEMIFINALI':2,'FINALE':3}
    if ser: R['po']=sorted(ser,key=lambda s:order.get(s[0],9))
    ff=[g for g in played if g['phaseType']['code']=='FF']
    if ff:
        def lab(g):
            n=rnd_name(g)
            return 'Finale' if 'CHAMP' in n else 'Finale 3° posto' if ('THIRD' in n or '3RD' in n) else 'Semifinale'
        R['ff']=[[lab(g)]+gl(g) for g in sorted(ff,key=lambda g:(g['date'],0))]
    return R
