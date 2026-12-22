import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl, oggi
# Aggrega le gare UEFA di una stagione: squadre, giocatori, minuti, moduli, titolari, risultati
import json, os, sys, re, collections
import numpy as np
from scipy.optimize import linear_sum_assignment
H=dl('ucl'); R=H+'/raw'
SC=os.path.dirname(os.path.abspath(__file__))
OV=json.load(open(SC+'/overrides.json')) if os.path.exists(SC+'/overrides.json') else {}
DOUBT=0.06
def sy_files(end):
    sy=end-1 if end<=2007 else end
    out=[];o=0
    while os.path.exists(f'{R}/s{sy}_{o}.json'):
        out+=json.load(open(f'{R}/s{sy}_{o}.json')); o+=500
    return out
def ld(fn):
    try: return json.load(open(fn))
    except Exception: return None
def pname(p):
    t=p.get('translations') or {}
    return (t.get('name') or {}).get('EN') or p.get('internationalName') or ''
NAMEFIX={'B. Dortmund':'Borussia Dortmund','H. Tel-Aviv':'Hapoel Tel Aviv','M. Tel-Aviv':'Maccabi Tel Aviv','Man City':'Manchester City','Man Utd':'Manchester United','S. Bratislava':'Slovan Bratislava','Union SG':'Union Saint-Gilloise','Atleti':'Atlético Madrid','Paris':'Paris Saint-Germain','GNK Dinamo':'Dinamo Zagabria','Bremen':'Werder Brema','Frankfurt':'Eintracht Francoforte','Crvena Zvezda':'Stella Rossa','Steaua București':'Steaua Bucarest','SK Rapid':'Rapid Vienna','Austria Wien':'Austria Vienna','Leipzig':'RB Lipsia','Leverkusen':'Bayer Leverkusen','Hamburg':'Amburgo','Mönchengladbach':'Borussia Mönchengladbach','Copenhagen':'Copenaghen','AEK Athens':'AEK Atene','Schalke':'Schalke 04','Newcastle':'Newcastle United','Leeds':'Leeds United','Tottenham':'Tottenham Hotspur','Leicester':'Leicester City','Shakhtar':'Shakhtar Donetsk','Zenit':'Zenit San Pietroburgo','Rubin':'Rubin Kazan','Salzburg':'Salisburgo','Deportivo':'Deportivo La Coruña','Celta':'Celta Vigo','Inter':'Inter','Sporting CP':'Sporting Lisbona','Stuttgart':'Stoccarda','Kairat Almaty':'Kairat Almaty','Dynamo Kyiv':'Dinamo Kiev','Legia Warszawa':'Legia Varsavia','Slavia Praha':'Slavia Praga','Sparta Praha':'Sparta Praga','CSKA Moskva':'CSKA Mosca','Spartak Moskva':'Spartak Mosca','Lokomotiv Moskva':'Lokomotiv Mosca','Bayern München':'Bayern Monaco','Lyon':'Lione','Marseille':'Olympique Marsiglia','Monaco':'Monaco','Levski Sofia':'Levski Sofia','Partizan':'Partizan Belgrado','Galatasaray':'Galatasaray'}
def tname(t):
    n=((t.get('translations') or {}).get('displayName') or {}).get('IT') or t.get('internationalName')
    return NAMEFIX.get(n,n)
def tname0(t):
    return ((t.get('translations') or {}).get('displayName') or {}).get('IT') or t.get('internationalName')
GROUPROUNDS=('UEFA Champions League','First group match stage','Second group match stage','First group stage','Second group stage','Group stage','League Phase')
def stage(m):
    n=m['round']['metaData']['name']
    if n in ('UEFA Champions League','First group match stage','First group stage','Group stage'): return 'G'
    if n in ('Second group match stage','Second group stage'): return 'G2'
    if n=='League Phase': return 'LP'
    return {'Final':'F','Semi-finals':'SF','Quarter-finals':'QF','Round of 16':'R16','First knock-out round':'R16','Knockout Phase Play-Offs':'KPO'}.get(n,n)
LINE={'GOALKEEPER':0,'DEFENDER':1,'MIDFIELDER':2,'FORWARD':3}
def match_minutes(m,l,ev):
    sc=m.get('score') or {}
    et=any((e.get('phase') or '').startswith('EXTRA') for e in ev) or 'extraTime' in sc or 'penalty' in sc
    end=120 if et else 90
    out={}
    for side in ('homeTeam','awayTeam'):
        T=l.get(side) or {}
        tid=(T.get('team') or m[side]).get('id')
        on={};off={};info={}
        for p in T.get('field',[]):
            pid=p['player']['id']; on[pid]=0; info[pid]=(p,1)
        for p in T.get('bench',[]):
            info.setdefault(p['player']['id'],(p,0))
        g=collections.Counter(); yc=collections.Counter(); rc=collections.Counter()
        for e in ev:
            a=((e.get('primaryActor') or {}).get('person') or {}).get('id'); b=((e.get('secondaryActor') or {}).get('person') or {}).get('id')
            ta=((e.get('primaryActor') or {}).get('team') or {}).get('id')
            mi=min(end,(e.get('time') or {}).get('minute') or 0)
            ty=e.get('type')
            if ty=='SUBSTITUTION' and (a in info or b in info):
                if a in on and a not in off: off[a]=mi
                if b: on[b]=mi
            elif ty in ('RED_CARD','RED_YELLOW_CARD') and a in info:
                if a in on and a not in off: off[a]=mi
                rc[a]+=1
            elif ty=='YELLOW_CARD' and a in info: yc[a]+=1
            elif ty=='GOAL' and a in info and (e.get('subType') or e.get('goalType'))!='OWN': g[a]+=1
        res={}
        for pid,(p,st) in info.items():
            if pid not in on: res[pid]=dict(p=p,st=0,min=0,g=0,yc=yc[pid],rc=rc[pid],pl=0); continue
            res[pid]=dict(p=p,st=st,min=max(1,off.get(pid,end)-on[pid]) if off.get(pid,end)>=on[pid] else 1,g=g[pid],yc=yc[pid],rc=rc[pid],pl=1)
        out[tid]=res
    return out
CANON=['4-4-2','4-3-3','4-2-3-1','4-3-1-2','4-4-1-1','4-1-4-1','4-5-1','4-3-2-1','4-2-2-2','4-2-4','3-5-2','3-4-3','3-4-2-1','3-4-1-2','3-5-1-1','3-3-3-1','5-3-2','5-4-1','4-1-3-2','3-1-4-2']
CRANK={f:k for k,f in enumerate(CANON)}
def _partitions(n,k):
    # tagli tra linee consecutive: n linee in k gruppi
    import itertools
    for cuts in itertools.combinations(range(1,n),k-1):
        b=(0,)+cuts+(n,)
        yield [(b[i],b[i+1]) for i in range(k)]
def formation_xy(field,relaxed=False):
    pts=[(q['player']['id'],q['fieldCoordinate']['x'],q['fieldCoordinate']['y']) for q in field if q.get('fieldCoordinate') and q['player'].get('fieldPosition')!='GOALKEEPER' and q['fieldCoordinate']['y']>150]
    if len(pts)!=10 and not (relaxed and len(pts)==9): return None
    pts.sort(key=lambda t:t[2])
    lines=[[pts[0]]]
    for p in pts[1:]:
        if p[2]-lines[-1][-1][2]<=40: lines[-1].append(p)
        else: lines.append([p])
    best=None
    for strict in (True,False):
      if best: break
      for k in (3,4):
        if len(lines)<k: continue
        for part in _partitions(len(lines),k):
            groups=[sum(lines[a:b],[]) for a,b in part]
            cnt=[len(g) for g in groups]
            if not 3<=cnt[0]<=5: continue
            lab='-'.join(map(str,cnt))
            if lab not in CRANK: continue
            ok=True
            for gi in (range(1,k-1) if strict else []):
                g=groups[gi]
                if len(g)==2 and all(abs(p[1]-500)>=250 for p in g): ok=False
            if strict and lab in ('4-3-2-1','3-4-2-1') and any(abs(p[1]-500)>=250 for p in groups[2]): ok=False
            if not ok: continue
            cost=sum(max(p[2] for p in g)-min(p[2] for p in g) for g in groups)+CRANK[lab]*2
            if best is None or cost<best[0]: best=(cost,lab,groups)
    if best is None:
        # ripiego: linee raggruppate fino a 4
        my=lambda L:sum(p[2] for p in L)/len(L)
        while len(lines)>4:
            k=min(range(len(lines)-1),key=lambda k:my(lines[k+1])-my(lines[k]))
            lines[k:k+2]=[lines[k]+lines[k+1]]
        groups=lines; lab='-'.join(str(len(g)) for g in groups)
    else: lab,groups=best[1],best[2]
    pos={p[0]:(k,p[1],p[2]) for k,L in enumerate(groups) for p in L}
    return lab,pos
def formation_rep(field,relaxed=False):
    c=collections.Counter(LINE.get(q['player'].get('fieldPosition'),-1) for q in field)
    if c[0]!=1 or c[-1] or (sum(c.values())!=11 and not (relaxed and sum(c.values())==10)): return None
    return f'{c[1]}-{c[2]}-{c[3]}'
def fill_unknown(G):
    # completa i reparti mancanti di una gara col modulo tipo delle gare complete della squadra
    fc=collections.Counter(g['fr'] for g in G if g['fr'])
    if not fc: return {}
    out={}
    for g in G:
        if g['fr'] or not g.get('field'): continue
        fl=g['field']; known=collections.Counter(); unk=[]
        for q in fl:
            l=LINE.get(q['player'].get('fieldPosition'))
            if l is None: unk.append(q['player']['id'])
            else: known[l]+=1
        if known[0]>1 or len(unk)>2: continue
        if known[0]==0:
            continue
        for F,_ in fc.most_common():
            need=[int(x) for x in F.split('-')]
            deficit=[need[i]-known[i+1] for i in range(3)]
            if min(deficit)<0 or sum(deficit)!=len(unk): continue
            lines=[i+1 for i in range(3) for _ in range(deficit[i])]
            if len(set(lines))==1:
                for pid in unk: out.setdefault(pid,collections.Counter())[lines[0]]+=1
                g['fr']=F
            break
    return out
def slot_label(cnt,li,rank,x):
    n=cnt[li]; side='' if x==500 else (' d.' if x<500 else ' s.')
    outer=rank in (0,n-1) and n>=4
    nl=len(cnt)
    if li==0:
        if n>=4: return ('Terzino'+side) if outer and n==4 else ('Esterno'+side) if outer else 'Difensore centrale'+('' if n<=2 or x==500 else side)
        return 'Difensore centrale'+('' if x==500 else side)
    if li==nl-1:
        if n==1: return 'Centravanti'
        if n==3 and rank in (0,2): return 'Ala'+side
        if n==3: return 'Centravanti'
        return 'Attaccante'+side
    mids=nl-2
    if mids==1:
        if n>=4 and outer: return 'Esterno'+side
        if n==3: return 'Mezzala'+side if rank in (0,2) else 'Regista'
        if n==2: return 'Mediano'+side
        if n==1: return 'Centrocampista'
        return 'Centrocampista'+('' if x==500 else side) if n==4 else ('Mezzala'+side if x!=500 else 'Regista')
    # due o piu linee di centrocampo
    if li==1:
        if n==1: return 'Mediano'
        if n==2: return 'Mediano'+side
        if n==3: return 'Mezzala'+side if rank in (0,2) else 'Regista'
        return 'Esterno'+side if outer else 'Centrocampista'+side
    if n>=4: return ('Esterno'+side) if rank in (0,n-1) else 'Mezzala'+side
    if n==3 and rank in (0,2): return 'Esterno offensivo'+side
    if n==2: return 'Trequartista'+side
    return 'Trequartista'
WSIDE=[('right',100),('left',900),('destr',100),('sinist',900)]
def wiki_pos():
    f=H+'/wikipos.json'
    return json.load(open(f)) if os.path.exists(f) else {}
WP=wiki_pos()
GP=json.load(open(H+'/gpos.json')) if os.path.exists(H+'/gpos.json') else {}
# reparti corretti a mano: valgono anche al posto di quello UEFA quando è sbagliato (dopo il reparto c'è il nome)
MAN={k:v.split()[0] for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pos_manual.json'))).items() if not k.startswith('_')}
GP.update(MAN)
# undicesimi titolari che mancano nelle distinte UEFA (altra fonte: vedi la nota nel file)
INTEGRA={k:v for k,v in json.load(open(SC+'/distinte_integrate.json')).items() if not k.startswith('_')}
def integra(mid,l,ev):
    """Aggiunge alla distinta UEFA il titolare mancante, con cambio e cartellino."""
    d=INTEGRA.get(str(mid))
    if not d: return ev
    for side in ('homeTeam','awayTeam'):
        T=l.get(side) or {}
        if (T.get('team') or {}).get('id')!=d['team'] or len(T.get('field',[]))!=10: continue
        T['field'].append({'player':{'id':d['id'],'internationalName':d['n'],'fieldPosition':d['pos']},'type':'PLAYER','jerseyNumber':d['no'],'fieldCoordinate':{'x':d['x'],'y':d['y']}})
        chi={'person':{'id':d['id']},'team':{'id':d['team']}}
        ev=ev if isinstance(ev,list) else []
        if 'out' in d:
            # il cambio c'e' gia' negli eventi UEFA, ma senza chi esce
            e=next((e for e in ev if e.get('type')=='SUBSTITUTION' and ((e.get('secondaryActor') or {}).get('team') or {}).get('id')==d['team'] and not ((e.get('primaryActor') or {}).get('person') or {}).get('id')),None)
            if e: e['primaryActor']=chi
            else: ev.append({'type':'SUBSTITUTION','time':{'minute':d['out']},'primaryActor':chi})
        if 'yc' in d: ev.append({'type':'YELLOW_CARD','time':{'minute':d['yc']},'primaryActor':chi})
    return ev
def side_of(pid):
    s=(WP.get(pid) or '').lower()
    best=None
    for k,v in WSIDE+[('centre',500),('center',500),('central',500),('striker',500),('goalkeeper',500)]:
        i=s.find(k)
        if i>=0 and (best is None or i<best[0]): best=(i,v)
    return best[1] if best else 500
def season(end):
    ms=[m for m in sy_files(end) if m.get('competitionPhase')=='TOURNAMENT' and m.get('status')=='FINISHED']
    ms.sort(key=lambda m:m['kickOffTime']['dateTime'])
    teams={}; games=collections.defaultdict(list)
    for m in ms:
        l=ld(f"{R}/m/{m['id']}_l.json") or {}; ev=ld(f"{R}/m/{m['id']}_e.json")
        ev=integra(m['id'],l,ev)
        for side in ('homeTeam','awayTeam'):
            TT=l.get(side) or {}
            # distinta con 10 titolari: recupera il mancante da chi esce in una sostituzione senza essere in distinta
            if len(TT.get('field',[]))==10:
                ids=set(q['player']['id'] for q in TT.get('field',[])+TT.get('bench',[]))
                tid_=(TT.get('team') or m[side]).get('id')
                subin=set(((e.get('secondaryActor') or {}).get('person') or {}).get('id') for e in ev if e.get('type')=='SUBSTITUTION')
                for e in sorted(ev,key=lambda e:e.get('type')!='SUBSTITUTION'):
                    if e.get('type') not in ('SUBSTITUTION','GOAL','YELLOW_CARD','RED_CARD','RED_YELLOW_CARD'): continue
                    if e.get('type')=='GOAL' and (e.get('subType') or e.get('goalType'))=='OWN': continue
                    pa=(e.get('primaryActor') or {}); per=pa.get('person') or {}
                    if e.get('type')!='SUBSTITUTION' and per.get('id') in subin: continue
                    if (pa.get('team') or {}).get('id')!=tid_ or not per.get('id') or per['id'] in ids: continue
                    pl={'id':per['id'],'internationalName':((per.get('translations') or {}).get('name') or {}).get('EN') or '','translations':per.get('translations') or {},'birthDate':per.get('birthDate'),'countryCode':per.get('countryCode'),'fieldPosition':per.get('fieldPosition')}
                    TT['field'].append({'player':pl,'type':'PLAYER','jerseyNumber':None,'rec':1}); ids.add(per['id'])
                    if len(TT['field'])==11: break
            for q in TT.get('field',[])+TT.get('bench',[]):
                pl=q['player']
                if pl['id'] in MAN or not pl.get('fieldPosition') and GP.get(pl['id']): pl['fieldPosition']=GP[pl['id']]
            # un solo portiere in campo: quello che e' portiere per ruolo; se nessuno, quello indicato come portiere nella distinta
            fl=TT.get('field',[])
            gks=[q for q in fl if q['player'].get('fieldPosition')=='GOALKEEPER']
            typed=[q for q in fl if q.get('type')=='GOALKEEPER']
            keep=gks[0] if len(gks)==1 else (typed[0] if typed else (gks[0] if gks else None))
            if len(gks)>1 and typed and typed[0] in gks: keep=typed[0]
            for q in fl:
                if q is keep: q['player']['fieldPosition']='GOALKEEPER'
                elif q['player'].get('fieldPosition')=='GOALKEEPER': q['player']['fieldPosition']=None
        if not isinstance(ev,list): ev=[]
        for side in ('homeTeam','awayTeam'):
            t=m[side]; teams.setdefault(t['id'],t)
        mm=match_minutes(m,l,ev) if l.get('homeTeam') else {}
        for side,oside in (('homeTeam','awayTeam'),('awayTeam','homeTeam')):
            tid=m[side]['id']; T=l.get(side) or {}
            fx=formation_xy(T.get('field',[])) if T.get('field') else None
            fxr=formation_xy(T.get('field',[]),True) if T.get('field') and not fx else None
            fr=formation_rep(T.get('field',[])) if T.get('field') else None
            co=[pname(c['person']) for c in T.get('coaches',[]) if c.get('person')]
            sc=m.get('score') or {}
            def gs(k):
                d=sc.get(k) or {}; return d.get('home' if side=='homeTeam' else 'away'),d.get('away' if side=='homeTeam' else 'home')
            gf,ga=gs('total') if sc.get('total') else (None,None)
            games[tid].append(dict(fxr=fxr,inc=len(T.get('field',[]))==10,field=T.get('field',[]),id=m['id'],d=m['kickOffTime']['date'],st=stage(m),opp=m[oside]['id'],home=side=='homeTeam',gf=gf,ga=ga,
                                   pl=mm.get(tid,{}),fx=fx,fr=fr,co=co,grp=((m.get('group') or {}).get('metaData') or {}).get('groupShortName')))
    return ms,teams,games
def team_season(end,tid,G,tinfo,forceF=None,forceMode=None):
    n=len(G)
    INF=fill_unknown(G)
    for g in G:
        for q in g.get('field',[]):
            pl=q['player']
            if not pl.get('fieldPosition') and pl['id'] in INF: pl['fieldPosition']=['GOALKEEPER','DEFENDER','MIDFIELDER','FORWARD'][INF[pl['id']].most_common(1)[0][0]]
    P={}
    late=set(g['id'] for g in G[n-max(1,round(n/3)):])
    for g in G:
        for pid,r in g['pl'].items():
            p=P.setdefault(pid,dict(id=pid,info=r['p']['player'],no=collections.Counter(),gp=0,gs=0,min=0,g=0,yc=0,rc=0,sq=0,xy=[],lines=collections.Counter(),late=0,ph=collections.defaultdict(lambda:[0,0,0,0,0,0]),first=None,last=None))
            p['sq']+=1; p['no'][r['p'].get('jerseyNumber')]+=1
            p['first']=p['first'] or g['d']; p['last']=g['d']
            if r['pl']:
                p['gp']+=1; p['min']+=r['min']; p['g']+=r['g']; p['yc']+=r['yc']; p['rc']+=r['rc']
                k='KO' if g['st'] not in ('G','G2','LP') else 'G'
                x=p['ph'][k]; x[0]+=1; x[1]+=r['st']; x[2]+=r['min']; x[3]+=r['g']; x[4]+=r['yc']; x[5]+=r['rc']
            if r['st']:
                p['gs']+=1
                if g['id'] in late: p['late']+=1
                p['lines'][LINE.get(r['p']['player'].get('fieldPosition'),-1)]+=1
                if g['fx'] and pid in g['fx'][1]: p['xy'].append((g['id'],)+g['fx'][1][pid])
    incall=False
    if not any(g['fr'] for g in G) and not any(g['fx'] for g in G):
        for g in G:
            if g.get('field'): g['fr']=formation_rep(g['field'],True)
        incall=any(g['fr'] for g in G)
    nxy=sum(1 for g in G if g['fx']); mode='xy' if nxy>=0.5*n and nxy>0 else 'rep'
    if forceMode: mode=forceMode
    fc=collections.Counter((g['fx'][0] if mode=='xy' else g['fr']) for g in G if (g['fx'] if mode=='xy' else g['fr']))
    if not fc:
        # nessuna gara con tutti i ruoli noti: reparti stimati dalla media dei ruoli noti, modulo non dichiarato
        avg=[0,0,0]; k=0
        for g in G:
            c=collections.Counter(LINE.get(q['player'].get('fieldPosition')) for q in g.get('field',[]))
            if c[0]==1: k+=1; avg=[avg[i]+c[i+1] for i in range(3)]
        if k and sum(avg):
            raw=[a/k for a in avg]; tot=sum(raw); cnt0=[max(1,round(r*10/tot)) for r in raw]
            while sum(cnt0)>10: cnt0[cnt0.index(max(cnt0))]-=1
            while sum(cnt0)<10: cnt0[raw.index(max(raw))]+=1
            fc=collections.Counter({'-'.join(map(str,cnt0)):0}); mode='rep'; incall=True
        else: mode='none'
    F=fc.most_common(1)[0][0] if fc else None
    if forceF: F=forceF
    cnt=[int(x) for x in F.split('-')] if F else []
    slots=[{'l':'Portiere','li':-1,'x':500,'y':50}]
    if mode=='xy':
        # posizioni medie dei ruoli nelle gare col modulo tipo
        acc=collections.defaultdict(list)
        for g in G:
            if not g['fx'] or g['fx'][0]!=F: continue
            byline=collections.defaultdict(list)
            for pid,(li,x,y) in g['fx'][1].items(): byline[li].append((x,y))
            for li,L in byline.items():
                L.sort(key=lambda t:t[0])
                for k,(x,y) in enumerate(L): acc[(li,k)].append((x,y))
        for (li,k) in sorted(acc,key=lambda t:(t[0],t[1])):
            xs=[a for a,_ in acc[(li,k)]]; ys=[b for _,b in acc[(li,k)]]
            x=round(sum(xs)/len(xs)); y=round(sum(ys)/len(ys))
            slots.append({'li':li,'k':k,'x':x,'y':y,'l':slot_label(cnt,li,k,round(x/100)*100 if abs(x-500)>=50 else 500)})
    elif mode=='rep':
        for li,c in enumerate(cnt):
            for k in range(c): slots.append({'li':li,'k':k,'x':None,'y':None,'l':['Difensore','Centrocampista','Attaccante'][li]})
    S=len(slots)
    # partenze per slot
    def slot_of_xy(li,x,y):
        best=None
        for si,s in enumerate(slots):
            if si==0: continue
            d=((s['x']-x)/100.0)**2+((s['y']-y)/100.0)**2*1.5
            if best is None or d<best[0]: best=(d,si)
        return best[1]
    PL=list(P.values())
    for p in PL:
        st=collections.Counter(); stl=collections.Counter()
        if p['info'].get('fieldPosition')=='GOALKEEPER' or (p['lines'] and p['lines'].most_common(1)[0][0]==0):
            st[0]=p['gs']; stl[0]=p['late']
        elif mode=='xy':
            ids_late=set(g['id'] for g in G[n-max(1,round(n/3)):])
            for gid,li,x,y in p['xy']:
                s=slot_of_xy(li,x,y); st[s]+=1
                if gid in ids_late: stl[s]+=1
            rest=p['gs']-len(p['xy'])
            if rest>0 and st: st[st.most_common(1)[0][0]]+=rest
        elif mode=='rep':
            for li,c in p['lines'].items():
                if li==-1: continue
                if li==0: st[0]+=c; continue
                for si,s in enumerate(slots):
                    if s['li']==li-1: st[si]+=c
            stl=collections.Counter({k:v*p['late']/max(1,p['gs']) for k,v in st.items()})
        p['sst']=st; p['sstl']=stl
    nl=max(1,n-(n-max(1,round(n/3))))
    # scelta degli undici: massimizza partenze nel ruolo, poi minuti medi, in dubbio l'ultimo terzo
    elig=[p for p in PL if p['gp']>=0.3*n or p['gs']>=0.3*n] or PL
    # almeno un portiere tra i candidati, anche se la porta è stata divisa fra molti
    por=[p for p in PL if p['sst'].get(0)]
    if S and por and not any(p['sst'].get(0) for p in elig): elig=elig+[max(por,key=lambda p:p['gs'])]
    W=np.zeros((len(elig),S))
    for i,p in enumerate(elig):
        mpg=p['min']/max(1,p['gp'])
        for s in range(S):
            W[i,s]=p['sst'].get(s,0)/max(1,n)+DOUBT*p['sstl'].get(s,0)/nl+0.0005*mpg/90
    for i,p in enumerate(elig):
        line=LINE.get(p['info'].get('fieldPosition'),1)
        unk=p['info'].get('fieldPosition') not in LINE
        for s in range(S):
            sl=slots[s]
            if s==0 and line!=0 and not p['sst'].get(0): W[i,s]=-10   # in porta solo i portieri
            elif W[i,s]==0 and unk: W[i,s]=-10
            elif W[i,s]==0:
                # mai partito in quel ruolo: ammesso solo se stesso reparto UEFA, con peso minimo
                ok=(s==0 and line==0) or (s>0 and line>0 and (mode!='rep' or sl['li']==line-1))
                if mode=='xy' and s>0 and line>0:
                    ok=ok and ((line==1 and sl['li']==0) or (line==3 and sl['li']==len(cnt)-1) or (line==2 and 0<sl['li']<len(cnt)-1) or len(cnt)<3)
                W[i,s]=1e-4*(p['min']/max(1,p['gp']))/90 if ok else -10
    starters={}
    if len(elig) and S:
        r,c=linear_sum_assignment(-W)
        for i,s in zip(r,c):
            if W[i,s]>-1: starters[elig[i]['id']]=int(s)
    for p in PL:
        if p['id'] in starters: p['slot']=starters[p['id']]; p['st']=1
        else:
            p['st']=0
            if p['sst']: p['slot']=p['sst'].most_common(1)[0][0]
            elif p['info'].get('fieldPosition') not in LINE: p['slot']=None
            else:
                line=LINE.get(p['info'].get('fieldPosition'),1)
                if line==0: p['slot']=0
                else:
                    cand=[si for si,s in enumerate(slots) if si>0 and (mode=='rep' and s['li']==line-1 or mode=='xy' and ((line==1 and s['li']==0) or (line==3 and s['li']==len(cnt)-1) or (line==2 and 0<s['li']<len(cnt)-1)))]
                    if not cand: cand=[si for si in range(1,S)] or [0]
                    sx=side_of(p['id'])
                    p['slot']=min(cand,key=lambda si:abs((slots[si]['x'] if slots[si]['x'] is not None else 500)-sx)) if mode=='xy' else cand[0]
        tot=sum(p['sst'].values()) or 1
        p['alt']=[] if p['slot'] is None else sorted(set(slots[s]['l'] for s,v in p['sst'].items() if s!=p['slot'] and v>=max(2,0.25*tot) and slots[s]['l']!=slots[p['slot']]['l']))
        k=f"C{end}/{tid}/{pname(p['info'])}"
        if k in OV: p['slot']=OV[k]
    return dict(P=PL,mode=mode,F=F,fc=fc.most_common(),slots=slots,n=n,inc=sum(1 for g in G if g['inc']),incall=incall)

ORDER=['G','G2','LP','KPO','R16','QF','SF','F']
def table(rows_matches,teams_ids,h2h=True):
    st={t:dict(w=0,d=0,l=0,gf=0,ga=0,ag=0) for t in teams_ids}
    for h,a,hg,ag in rows_matches:
        if hg is None: continue
        for t,f,c,away in ((h,hg,ag,0),(a,ag,hg,1)):
            if t not in st: continue
            s=st[t]; s['gf']+=f; s['ga']+=c; s['ag']+=f if away else 0
            s['w' if f>c else 'd' if f==c else 'l']+=1
    pts=lambda t:3*st[t]['w']+st[t]['d']
    def key(t,sub=None):
        return (pts(t),st[t]['gf']-st[t]['ga'],st[t]['gf'])
    L=sorted(st,key=lambda t:key(t),reverse=True)
    if h2h:
        # spareggio scontri diretti tra squadre a pari punti
        out=[];i=0
        while i<len(L):
            j=i
            while j+1<len(L) and pts(L[j+1])==pts(L[i]): j+=1
            grp=L[i:j+1]
            if len(grp)>1:
                sub={t:dict(p=0,gd=0,gf=0,ag=0) for t in grp}
                for h,a,hg,ag in rows_matches:
                    if h in sub and a in sub and hg is not None:
                        sub[h]['gf']+=hg; sub[a]['gf']+=ag; sub[a]['ag']+=ag; sub[h]['gd']+=hg-ag; sub[a]['gd']+=ag-hg
                        sub[h]['p']+=3 if hg>ag else 1 if hg==ag else 0; sub[a]['p']+=3 if ag>hg else 1 if hg==ag else 0
                grp.sort(key=lambda t:(sub[t]['p'],sub[t]['gd'],sub[t]['gf'],sub[t]['ag'],st[t]['gf']-st[t]['ga'],st[t]['gf']),reverse=True)
            out+=grp; i=j+1
        L=out
    return [[t,st[t]['w'],st[t]['d'],st[t]['l'],st[t]['gf'],st[t]['ga'],pts(t)] for t in L]
def results(end,ms,code):
    res={}
    byst=collections.defaultdict(list)
    for m in ms: byst[stage(m)].append(m)
    def mrow(m):
        sc=(m.get('score') or {}).get('total') or {}
        return (code(m['homeTeam']['id']),code(m['awayTeam']['id']),sc.get('home'),sc.get('away'))
    for st,key in (('G','g'),('G2','g2'),('LP','lp')):
        if not byst.get(st): continue
        grp=collections.defaultdict(list)
        for m in byst[st]: grp[((m.get('group') or {}).get('metaData') or {}).get('groupShortName') or ''].append(m)
        out=[]
        for gname in sorted(grp):
            tids=sorted(set(x for m in grp[gname] for x in (code(m['homeTeam']['id']),code(m['awayTeam']['id']))))
            rows=table([mrow(m) for m in grp[gname]],tids,h2h=(st!='LP'))
            out.append([gname.replace('Group ',''),rows])
        res[key]=out
    ko=[]
    for st in ('KPO','R16','QF','SF','F'):
        L=byst.get(st) or []
        ties=collections.OrderedDict()
        for m in L:
            k=tuple(sorted((m['homeTeam']['id'],m['awayTeam']['id'])))
            ties.setdefault(k,[]).append(m)
        for k,legs in ties.items():
            legs.sort(key=lambda m:m['kickOffTime']['date'])
            a,b=legs[0]['homeTeam']['id'],legs[0]['awayTeam']['id']
            ga=gb=0; G=[];note=''
            for m in legs:
                sc=m.get('score') or {}; t=sc.get('total') or {}
                hg,ag=t.get('home'),t.get('away')
                if hg is None: continue
                if m['homeTeam']['id']==a: ga+=hg; gb+=ag
                else: ga+=ag; gb+=hg
                ex=''
                if sc.get('penalty'): ex=f" (dcr {sc['penalty']['home']}-{sc['penalty']['away']})"
                elif any(x in json.dumps(m.get('winner') or {}) for x in ('EXTRA_TIME',)): ex=' (dts)'
                G.append([code(m['homeTeam']['id']),hg,code(m['awayTeam']['id']),ag,ex,m['kickOffTime']['date']])
            w=(legs[-1].get('winner') or {})
            wt=((w.get('aggregate') or w.get('match') or {}).get('team') or {}).get('id')
            reason=(w.get('aggregate') or w.get('match') or {}).get('reason') or ''
            if reason=='WIN_ON_AWAY_GOALS': note='gol in trasferta'
            elif 'PENALT' in reason: note='rigori'
            elif 'EXTRA' in reason: note='supplementari'
            ko.append([st,code(a),ga,code(b),gb,G,code(wt) if wt else None,note])
    res['ko']=ko
    return res
EXIT={'G':'G','G2':'G2','LP':'LP','KPO':'KPO','R16':'R16','QF':'QF','SF':'SF','F':'F'}
def esito(tid_code,res,live):
    best='G'
    for k in ('g2','lp'):
        for _,rows in res.get(k,[]):
            if any(r[0]==tid_code for r in rows): best={'g2':'G2','lp':'LP'}[k]
    for x in res.get('ko',[]):
        if tid_code in (x[1],x[3]):
            if ORDER.index(x[0])>=ORDER.index(best): best=x[0]
            if x[0]=='F' and x[6]==tid_code: best='C'
    if live and best!='C': return ''
    return best

LINEC=['P','D','C','A']
def build(end):
    ms,teams,games=season(end)
    code=lambda tid:'T'+str(tid)
    res=results(end,ms,code)
    live=not any(x[0]=='F' and x[6] for x in res.get('ko',[]))  # in corso finché non c'è il vincitore della finale
    NOTE={1996:"Fase a gironi con 16 squadre in 4 gironi: le prime due ai quarti di finale.",1997:"Fase a gironi con 16 squadre in 4 gironi: le prime due ai quarti di finale.",1998:"Fase a gironi con 24 squadre in 6 gironi: ai quarti le 6 vincitrici e le 2 migliori seconde.",1999:"Fase a gironi con 24 squadre in 6 gironi: ai quarti le 6 vincitrici e le 2 migliori seconde.",
          2000:"Dal 1999-2000 al 2002-03: 32 squadre, prima fase a gironi e seconda fase a gironi (16 squadre in 4 gironi) prima dei quarti.",
          2025:"Dal 2024-25 la fase a gironi è sostituita da una fase campionato a 36 squadre (8 gare ciascuna): prime 8 agli ottavi, dalla 9ª alla 24ª agli spareggi.",
          }
    for y in (2001,2002,2003): NOTE[y]=NOTE[2000]
    for y in range(2026,end+1): NOTE.setdefault(y,NOTE[2025])
    if live: NOTE[end]=(f"Stagione in corso: dati aggiornati alle gare giocate al {oggi()}.")
    if end in NOTE: res['note']=NOTE[end]
    T=[]; CL={}
    for tid,G in games.items():
        t=teams[tid]; c=code(tid)
        CL[c]={'n':tname(t),'cr':t.get('mediumLogoUrl') or t.get('logoUrl'),'cc':t.get('countryCode')}
        ts=team_season(end,tid,G,t)
        ALTF=[]
        if ts['mode'] in ('xy','rep') and not ts['incall']:
            for f_,nf in ts['fc'][1:6]:
                sub=[g for g in G if (g['fx'] and g['fx'][0]==f_) if ts['mode']=='xy'] if ts['mode']=='xy' else [g for g in G if g['fr']==f_]
                if not sub: continue
                ALTF.append((f_,team_season(end,tid,sub,t,forceF=f_,forceMode=ts['mode'])))
        w=sum(1 for g in G if g['gf'] is not None and g['gf']>g['ga']); d=sum(1 for g in G if g['gf'] is not None and g['gf']==g['ga']); l=sum(1 for g in G if g['gf'] is not None and g['gf']<g['ga'])
        gf=sum(g['gf'] or 0 for g in G); ga=sum(g['ga'] or 0 for g in G)
        # allenatori e cambi
        co=[]
        for g in G:
            for nm in g['co'][:1]:
                if not co or co[-1][0]!=nm: co.append([nm,g['d'],g['d']])
                else: co[-1][2]=g['d']
        P=ts['P']
        def pk(p):
            i=p['info']; gp=p['gp']
            return [p['id'],pname(i),(LINEC[LINE[i['fieldPosition']]] if i.get('fieldPosition') in LINE else ''),None,i.get('countryCode') or '',(i.get('birthDate') or '')[:4],(p['no'].most_common(1)[0][0] if p['no'] else '') or '',gp,p['gs'],
                    round(p['min']/gp,1) if gp else 0,p['g'],p['yc'],p['rc'],p['min'],p['sq'],p['slot'],p['st'],side_of(p['id']),p['alt'],i.get('detailedFieldPosition') or '']
        P.sort(key=lambda p:(-p['st'],-p['gs'],-p['min']))
        pp=[pk(p) for p in P if p['gp']>0 or p['sq']>0]
        idx={x[0]:k for k,x in enumerate(pp)}
        alt=[]
        for f_,a in ALTF:
            rows=[[idx[q['id']],q['slot'],q['st'],q['gp'],q['gs'],round(q['min']/q['gp'],1) if q['gp'] else 0,q['g'],q['alt']] for q in a['P'] if q['id'] in idx and (q['gp'] or q['st'])]
            alt.append({'f':f_,'sl':[[s_['l'],s_['li'],s_['x'],s_['y']] for s_ in a['slots']],'p':rows})
        PH={}
        for k in ('G','KO'):
            rows=[[idx[p['id']]]+[p['ph'][k][0],p['ph'][k][1],round(p['ph'][k][2]/p['ph'][k][0],1),p['ph'][k][3],p['ph'][k][4],p['ph'][k][5],p['ph'][k][2]] for p in P if p['id'] in idx and p['ph'][k][0]]
            gg=[g for g in G if (g['st'] in ('G','G2','LP'))==(k=='G') and g['gf'] is not None]
            if rows and gg: PH[k]={'w':sum(g['gf']>g['ga'] for g in gg),'d':sum(g['gf']==g['ga'] for g in gg),'l':sum(g['gf']<g['ga'] for g in gg),'gf':sum(g['gf'] for g in gg),'ga':sum(g['ga'] for g in gg),'p':rows}
        if len(PH)<2: PH={}
        T.append({'c':c,'n':tname(t),'w':w,'d':d,'l':l,'gf':gf,'ga':ga,'r':esito(c,res,live),'co':[x[0] for x in co],
                  'f':ts['F'],'fc':ts['fc'][:6],'af':alt,'inc':ts['inc'],'incall':1 if ts['incall'] else 0,'mode':ts['mode'],'sl':[[s['l'],s['li'],s['x'],s['y']] for s in ts['slots']],'p':pp,'ph':PH,
                  'mv':{'a':[],'d':[],'c':[[x[0],x[1] if k else None,x[2] if k<len(co)-1 else None] for k,x in enumerate(co)]} ,'_dates':[g['d'] for g in G],
                  'fl':{p['id']:[p['first'],p['last']] for p in P},'gm':[[g['d'],g['st'],code(g['opp']),1 if g['home'] else 0,g['gf'],g['ga'],(g['fx'][0] if g['fx'] else ('n.d.' if ts['mode']=='xy' else g['fr'])) or ''] for g in G]})
    T.sort(key=lambda t:t['n'])
    return {'c':f'C{end}','l':f'{end-1}-{str(end)[2:]}','live':live,'t':T,'res':res},CL
if __name__=='__main__':
    ys=[int(a) for a in sys.argv[1:]] or list(range(1996,2028))
    os.makedirs(H+'/agg',exist_ok=True)
    for y in ys:
        s,cl=build(y)
        json.dump({'s':s,'cl':cl},open(f'{H}/agg/s{y}.json','w'),ensure_ascii=False)
        from collections import Counter
        print(y,len(s['t']),Counter(t['mode'] for t in s['t']),Counter(t['f'] for t in s['t']).most_common(4),flush=True)
