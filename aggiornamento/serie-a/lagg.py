import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
import json,os,glob,re,sys,unicodedata
from collections import defaultdict,Counter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import slots
O=dl('lba')
CH=json.load(open(O+'/champs.json'))['competitions']
def L(f):
    try: return json.load(open(f))
    except Exception: return None
def cap(s):
    if not s: return s
    def c(w):
        if w.upper()==w or w.lower()==w:
            w='-'.join(p[:1].upper()+p[1:].lower() for p in w.split('-'))
            w="'".join(p[:1].upper()+p[1:] if i else p for i,p in enumerate(w.split("'")))
            if w.startswith('Mc') and len(w)>2: w='Mc'+w[2].upper()+w[3:]
        return w
    return ' '.join(c(w) for w in s.split())
def pname(n,s): return (cap((n or '').strip())+' '+cap((s or '').strip())).strip()
# ruolo ufficiale LBA -> profilo base (1=PG..5=C)
ROLE={'playmaker':1.15,'play':1.15,'play/guardia':1.6,'guardia/play':1.6,'guardia':2.1,'guardia/ala':2.6,'ala/guardia':2.6,'ala piccola':3.1,'ala':3.5,'ala grande':4.0,'ala/centro':4.25,'ala/pivot':4.25,'centro/ala':4.4,'pivot/ala':4.4,'centro':4.85,'pivot':4.85}
ROLES=Counter()
BIO={}  # player_id -> dict(role,h,nat,by)  (from all rosters, latest non-empty)
for f in sorted(glob.glob(O+'/*/roster_*.json')):
    d=L(f)
    if not d: continue
    for p in d.get('players') or []:
        b=BIO.setdefault(p['id'],{})
        r=(p.get('player_role') or '').strip().lower().strip('-').strip()
        if r: ROLES[r]+=1; b.setdefault('roles',Counter())[r]+=1
        if p.get('height'): b['h']=max(b.get('h',0),p['height'])
        if p.get('country'): b['nat']=p['country']
        if p.get('birth_date'): b['by']=p['birth_date'][:4]
EXTRA=L(O+'/players_extra.json') or {}
for pid,p in EXTRA.items():
    b=BIO.setdefault(int(pid),{})
    r=(p.get('player_role') or '').strip().lower()
    if r and not b.get('roles'): b['roles']=Counter({r:1})
    if p.get('height') and not b.get('h'): b['h']=p['height']
    if p.get('country') and not b.get('nat'): b['nat']=p['country']
    if p.get('birth_date') and not b.get('by'): b['by']=p['birth_date'][:4]
def pscore(p):
    m=max(p['sec']/60,1)
    a36=p['ast']/m*36; r36=p['reb']/m*36; t36=p.get('fg3a',0)/m*36; b36=p.get('blk',0)/m*36; o36=p.get('oreb',0)/m*36
    base=ROLE.get(p.get('role') or '')
    h=p.get('h') or 0
    H=lambda ref,k:(h-ref)*k if h else 0
    if base is None:
        s=3.0+H(200,0.07)+(r36-6)*0.06-(a36-3)*0.1; lo,hi=1,5
    elif base<2.4:   # playmaker, play/guardia, guardia: assist e altezza separano PG da SG
        s=base+(3.8-a36)*0.12+H(192,0.03); lo,hi=(1,2.6) if base<2 else (1.3,3.0)
    elif base<3:     # guardia/ala: tra SG e SF, decidono altezza e rimbalzi; il tiro da 3 non conta
        s=base+H(198,0.04)+(r36-5)*0.05-max(0,a36-4)*0.08; lo,hi=1.8,3.4
    elif base<3.9:   # ala: altezza, rimbalzi, stoppate verso PF; tiro da 3 e assist verso SF
        s=base+H(201,0.045)+(r36-6.5)*0.06+(o36-1.8)*0.08+b36*0.2-(t36-3)*0.07-max(0,a36-3)*0.05; lo,hi=2.5,4.6
    else:            # lunghi: il tiro da 3 separa solo PF da C, non li sposta tra le ali piccole
        s=base+H(207,0.025)+(o36-2.4)*0.05+b36*0.08-max(0,t36-1.5)*0.06; lo,hi=(3.6,5) if base<4.6 else (4.0,5)
    return max(lo,min(hi,s))
slots.pscore=pscore
def season_label(y): return f"{y}-{str(y+1)[2:]}"
OUT=[];CLUB={}
REVOKED={2011:'C51',2012:'C51'}
# Coppa Italia (Final Eight) per anno di inizio stagione; 2011-12 e 2012-13 revocate a Siena (fonte: en.wikipedia Italian Basketball Cup)
CUP={1997:'C5',1998:'C6',1999:'C56',2000:'C6',2001:'C6',2002:'C56',2003:'C56',2004:'C56',2005:'C42',2006:'C56',2007:'C1',2008:'C51',2009:'C51',2010:'C51',2013:'C52',2014:'C52',2015:'C28',2016:'C28',2017:'C53',2018:'C100',2019:'C61',2020:'C28',2021:'C28',2022:'C8',2023:'C42',2024:'C104',2025:'C28'}  # scudetti di Siena revocati dalla FIP il 7 ottobre 2016
OV=L(os.path.join(os.path.dirname(os.path.abspath(__file__)),'overrides.json')) or {}
STAGE={'ottavi':'OTTAVI','quarti':'QUARTI','semifinal':'SEMIFINALI','finale':'FINALE','final':'FINALE','primo turno':'OTTAVI'}
def stage_of(name):
    n=name.lower()
    for k,v in (('ottavi','OTTAVI'),('quarti','QUARTI'),('semifinal','SEMIFINALI'),('finale 3','TERZO'),('final','FINALE'),('play-in','PI'),('play in','PI')):
        if k in n: return v
    return n.upper()
RESCODE={'FINALE':'F','SEMIFINALI':'SF','QUARTI':'QF','OTTAVI':'O','PI':'PI'}
ys=sorted({c['year'] for c in CH if c['cserie_code']=='A1' and c['year']>=1997})
for y in ys:
    if not os.path.exists(f'{O}/{y}/teams.json'): continue
    teams=L(f'{O}/{y}/teams.json')['teams']
    tid2club={}
    for t in teams:
        code='C%d'%t['club_id']; tid2club[t['id']]=code
    games=[];phase_of={}
    rs_ids=[];po_ids=[]
    for c in [c for c in CH if c['year']==y and c['cserie_code']=='A1']:
        (rs_ids if c['ctype_code']=='RS' else po_ids).append(c['id'])
        for f in glob.glob(f"{O}/{y}/cal_{c['id']}_*.json"):
            if f.endswith('_first.json'): continue
            d=L(f)
            for m in (d or {}).get('matches') or []:
                m['_ph']=c['ctype_code']; games.append(m)
    seen=set();G=[]
    for m in games:
        if m['id'] in seen: continue
        seen.add(m['id']); G.append(m)
    G.sort(key=lambda m:m['match_datetime'] or '')
    played=[m for m in G if str(m['game_status'])=='2' and m['home_final_score'] is not None and (m['home_final_score'] or m['visitor_final_score'])]
    live=(y==ys[-1])
    def code_of(tid,name):
        if tid in tid2club: return tid2club[tid]
        k='X%d'%tid; CLUB.setdefault(k,{'n':name,'cr':None,'ext':1}); return k
    W=Counter();Lo=Counter();phase=defaultdict(lambda:'RS')
    tdates=defaultdict(set); mdate={}; rsdates=defaultdict(set)
    for m in played:
        if m['_ph']=='RS':
            rsdates[code_of(m['h_team_id'],m['h_team_name'])].add((m.get('match_datetime') or '')[:10]); rsdates[code_of(m['v_team_id'],m['v_team_name'])].add((m.get('match_datetime') or '')[:10])
        dd=(m.get('match_datetime') or '')[:10]; mdate[m['id']]=dd
        tdates[code_of(m['h_team_id'],m['h_team_name'])].add(dd); tdates[code_of(m['v_team_id'],m['v_team_name'])].add(dd)
    series=defaultdict(list)
    for m in played:
        h=code_of(m['h_team_id'],m['h_team_name']); v=code_of(m['v_team_id'],m['v_team_name'])
        hw=m['home_final_score']>m['visitor_final_score']
        W[h if hw else v]+=1; Lo[v if hw else h]+=1
        if m['_ph']=='PO':
            st=stage_of(m.get('day_name') or '')
            series[(st,frozenset((h,v)))].append(m)
    ser=[]
    order={'PI':-1,'OTTAVI':0,'QUARTI':1,'SEMIFINALI':2,'TERZO':2.5,'FINALE':3}
    best={}
    champ=None
    for (st,pair),gs in series.items():
        gs.sort(key=lambda m:m['match_datetime'] or '')
        a,b=[code_of(gs[0]['h_team_id'],gs[0]['h_team_name']),code_of(gs[0]['v_team_id'],gs[0]['v_team_name'])]
        w={a:0,b:0};pts={a:0,b:0}
        for m in gs:
            h=code_of(m['h_team_id'],m['h_team_name']); v=code_of(m['v_team_id'],m['v_team_name'])
            w[h if m['home_final_score']>m['visitor_final_score'] else v]+=1
            pts[h]+=m['home_final_score']; pts[v]+=m['visitor_final_score']
        win=max((a,b),key=lambda c:(w[c],pts[c]))
        gl=[[m['match_datetime'][:10],code_of(m['h_team_id'],m['h_team_name']),m['home_final_score'],code_of(m['v_team_id'],m['v_team_name']),m['visitor_final_score']] for m in gs]
        ser.append([st,a,w[a],b,w[b],gl,win])
        for c in (a,b):
            if order.get(st,0)>=order.get(best.get(c,'x'),-9): best[c]=st
        if st=='FINALE' and not live: champ=win
    if live and series:
        fin=[s for s in ser if s[0]=='FINALE']
        if fin and max(fin[0][2],fin[0][4])>=(3 if y<2000 else 4) : champ=fin[0][6]; live=False
    # official standings (last RS round)
    rs=[]
    for cid in rs_ids:
        f=glob.glob(f'{O}/{y}/rank_{cid}.json')
        d=L(f[0]) if f else None
        st=(d or {}).get('standings')
        if isinstance(st,dict): st=[st]
        if st:
            rows=[[code_of(r['team_id'],r['team_name']),r['wins'],r['defeats'],r['points_made'],r['points_suffered'],r['position']] for r in st]
            rs.append(['',sorted(rows,key=lambda x:x[5])])
    if not rs:  # fallback: computed from RS games
        w=Counter();l=Counter();pf=Counter();pa=Counter()
        for m in played:
            if m['_ph']!='RS': continue
            h=code_of(m['h_team_id'],m['h_team_name']); v=code_of(m['v_team_id'],m['v_team_name'])
            hw=m['home_final_score']>m['visitor_final_score']
            w[h if hw else v]+=1; l[v if hw else h]+=1
            pf[h]+=m['home_final_score'];pa[h]+=m['visitor_final_score'];pf[v]+=m['visitor_final_score'];pa[v]+=m['home_final_score']
        OFF={}
        for t in teams:
            ro=L(f"{O}/{y}/roster_{t['id']}.json") or {}
            for rk in ro.get('ranking') or []:
                if rk.get('championship_type_name')=='Regular Season' and rk.get('year')==y:
                    mm=re.match(r'\s*(\d+)',rk.get('result') or '')
                    if mm: OFF[tid2club[t['id']]]=int(mm.group(1))
        rows=sorted([[c,w[c],l[c],pf[c],pa[c],0] for c in set(w)|set(l)],key=lambda x:(OFF.get(x[0],99),-x[1]/max(1,x[1]+x[2]),-(x[3]-x[4])))
        for i,r in enumerate(rows): r[5]=OFF.get(r[0]) or i+1
        if rows: rs.append(['',rows])
    res={}
    if rs: res['rs']=rs
    if y==2019: res['note']="Stagione interrotta a marzo 2020 per la pandemia: scudetto non assegnato, classifica al momento dello stop."
    if y==2023: res['note']="Playoff ricostruiti dai referti delle singole gare (il calendario per giornata dell'archivio Lega è incompleto per questa stagione)."
    if REVOKED.get(y): res['note']="Scudetto revocato a Siena dalla Federazione il 7 ottobre 2016 per illeciti contabili e fiscali; il titolo non è stato riassegnato."
    if ser: res['po']=sorted([s for s in ser if s[0]!='PI'],key=lambda s:order.get(s[0],9))
    pi=[s for s in ser if s[0]=='PI']
    if pi: res['pi']=[g for s in pi for g in s[5]]
    # late-season window: box scores of the last sampled RS rounds
    boxes={}
    for f in glob.glob(f'{O}/{y}/box/*.json'):
        d=L(f)
        if d and d.get('scores'): boxes[int(os.path.basename(f)[:-5])]=d
    rsg=[m for m in played if m['_ph']=='RS']
    late_ids=set()
    if rsg:
        days=sorted({m['day_serial'] for m in rsg if m.get('day_serial') is not None})
        lastd=set(days[-8:])
        late_ids={m['id'] for m in rsg if m.get('day_serial') in lastd}
    cdates=defaultdict(dict); coaches=defaultdict(Counter); late=defaultdict(lambda:defaultdict(lambda:[0,0,0.0])); lg=Counter()
    for gid,d in boxes.items():
        mt=d['match']
        for side,tk,ck in (('ht','h_team_id','home'),('vt','v_team_id','visitor')):
            tc=tid2club.get(mt[tk])
            if not tc: continue
            ce=(d.get('coaches_extra') or {}).get(ck)
            if ce:
                cn=pname(ce.get('name'),ce.get('surname')); coaches[tc][cn]+=1
                cd=cdates[tc].setdefault(cn,[ce.get('start_date') or '',ce.get('end_date') or '',[]]); cd[2].append((mt.get('match_datetime') or '')[:10])
            if gid in late_ids:
                lg[tc]+=1
                for r in (d['scores'].get(side) or {}).get('rows') or []:
                    if not r.get('player_id'): continue
                    x=late[tc][r['player_id']]
                    if (r.get('sec') or 0)>0 or str(r.get('sf'))=='1':
                        x[1]+=1; x[2]+=(r.get('sec') or 0)
                    if str(r.get('sf'))=='1': x[0]+=1
    T=[]
    for t in teams:
        tc=tid2club[t['id']]
        st=L(f"{O}/{y}/stats_{t['id']}.json") or {}
        ro=L(f"{O}/{y}/roster_{t['id']}.json") or {}
        rmap={p['id']:p for p in ro.get('players') or []}
        co=ro.get('coach')
        if co and co.get('surname'):
            nm=pname(co.get('name'),co.get('surname'))
            if nm not in coaches[tc]: coaches[tc][nm]+=0.5
        ps=[]
        for p in st.get('players') or []:
            gp=p.get('played_matches') or 0
            if gp<=0: continue
            pid=p['player_id']; rp=rmap.get(pid,{}); b=BIO.get(pid,{})
            role=(rp.get('player_role') or '').strip().lower() or (b['roles'].most_common(1)[0][0] if b.get('roles') else '')
            x=late[tc].get(pid,[0,0,0.0])
            q={'id':str(pid),'n':pname(p['player_name'],p['player_surname']),'role':role,'pos':role,'h':rp.get('height') or b.get('h') or 0,
               'nat':rp.get('country') or b.get('nat') or '','by':(rp.get('birth_date') or '')[:4] or b.get('by',''),'no':(rp.get('player_number') if rp.get('player_number') not in (None,'0','00',0) else '') or '',
               'gp':gp,'gs':p.get('start_formation') or 0,'sec':(p.get('played_minutes_sum') or 0)*60,'pts':p.get('points_sum') or 0,'reb':p.get('total_rebound_sum') or 0,
               'ast':p.get('assists_sum') or 0,'pir':p.get('rating_lega_sum') or 0,'blk':p.get('ball_stop_given_sum') or 0,'fg3a':p.get('shots_3p_total_sum') or 0,'fg3m':p.get('shots_3p_realized_sum') or 0,
               'oreb':p.get('offensive_rebound_sum') or 0,'lgs':x[0],'lgp':x[1],'lsec':x[2],'lg':lg[tc]}
            if q['sec']<=0: q['sec']=60
            ps.append(q)
        if not ps: continue
        slots.assign(ps)
        for q in ps:
            k=f"A{y}/{tc}/{q['n']}"
            if k in OV: q['slot']=OV[k]; q['ovr']=1
        ps.sort(key=lambda q:-q['sec'])
        r='C' if tc==champ else RESCODE.get(best.get(tc),'RS')
        if r=='C' and REVOKED.get(y)==tc: r='CR'
        if r=='F' and live: r='F'
        cl=[c for c,_ in coaches[tc].most_common()]
        CLUB.setdefault(tc,{'n':None,'cr':None,'codes':Counter(),'names':Counter()})
        CLUB[tc]['codes'][t.get('club_code') or '']+=1; CLUB[tc]['names'][t['name']]+=1
        if t.get('logo_key'): CLUB[tc]['cr']='https://lba-media.s3.eu-south-1.amazonaws.com/'+t['logo_key']
        def pack(p):
            g=p['gp']
            return [p['id'],p['n'],'',p['h'] or 0,p['nat'],p['by'],str(p['no']),g,p['gs'],round(p['sec']/60/g,1),round(p['pts']/g,1),round(p['reb']/g,1),round(p['ast']/g,1),round(p['pir']/g,1),
                    round(p['fg3m']/p['fg3a']*100) if p['fg3a']>=10 else None,p['slot'],p['st'],p['ps'],slots.alts(p),p['role']]
        # movimenti in corso di stagione
        tds=sorted(tdates.get(tc,[]))
        mv=None
        if tds:
            F,Lt=tds[0],tds[-1]; A=[];D=[]; K=max(2,round(0.1*len(tds)))
            gpby={str(p['player_id']):p for p in st.get('players') or []}
            for rp in ro.get('players') or []:
                q=gpby.get(str(rp['id']))
                sd=(rp.get('start_date') or '')[:10]
                if q and ((q.get('played_matches') or 0)>=3 or (q.get('played_minutes_sum') or 0)/max(1,q.get('played_matches') or 0)>=8) and sd and sum(1 for d in tds if d<sd)>=K: A.append([str(rp['id']),pname(rp.get('name'),rp.get('surname')),sd,q['played_matches']])
            for pid,q in gpby.items():
                if int(pid) in rmap: continue
                gp=q.get('played_matches') or 0
                pm=L(f"{O}/{y}/pm_{pid}.json")
                if not pm or gp<=0: continue
                ds=sorted(mdate[r_['championships_match_id']] for r_ in ((pm.get('matches_stats') or {}).get('data') or []) if r_.get('team_id')==t['id'] and r_.get('championships_match_id') in mdate)
                if not ds: continue
                after=sum(1 for d in tds if d>ds[-1]); before=sum(1 for d in tds if d<ds[0])
                nm=pname(q['player_name'],q['player_surname'])
                rsl=max(rsdates.get(tc) or [Lt]); mpg=(q.get('played_minutes_sum') or 0)/gp
                if after>=K and ds[-1]<rsl:
                    D.append([pid,nm,ds[-1],gp])
                    if before>=K and mpg>=10: A.append([pid,nm,ds[0],gp])
            C=[]
            for cn,(sd,ed,gd) in cdates[tc].items():
                C.append([cn,sd[:10] if sd and sd[:10]>F else '',ed[:10] if ed and ed[:10]<Lt else ''])
            if co and co.get('surname') and pname(co.get('name'),co.get('surname')) not in cdates[tc]: C.append([pname(co.get('name'),co.get('surname')),'',''])
            C.sort(key=lambda x:(x[1] or '0',x[2] or '9'))
            for i_ in range(1,len(C)):
                if not C[i_][1] and C[i_-1][2]: C[i_][1]=C[i_-1][2]
            mv={'a':sorted(A,key=lambda x:x[2]),'d':sorted(D,key=lambda x:x[2]),'c':C}
        T.append({'c':tc,'n':t['name'],'w':W[tc],'l':Lo[tc],'r':r,'co':cl,'p':[pack(p) for p in ps],'mv':mv})
    T.sort(key=lambda t:-t['w']/max(1,t['w']+t['l']))
    MVNOTE="Arrivi: data del tesseramento ufficiale (o prima gara, per chi poi è ripartito). Partenze: data dell'ultima gara giocata con la squadra; esclusi i giovani con pochi minuti. Allenatori: date del contratto lette dai referti della 1ª giornata, di metà stagione e delle ultime 8."
    OUT.append({'c':f'A{y}','mvnote':MVNOTE,'l':season_label(y),'live':live,'src':'lba','comp':'','t':T,'res':res,'lateN':len(late_ids),'boxN':len([g for g in boxes if g in late_ids])})
    print(y,len(T),'teams','champ',champ,'live',live,'late',len(late_ids),'box',len([g for g in boxes if g in late_ids]),file=sys.stderr)
json.dump({'S':OUT,'C':{k:{kk:(dict(vv) if isinstance(vv,Counter) else vv) for kk,vv in v.items()} for k,v in CLUB.items()},'ROLES':dict(ROLES)},open(O+'/agg.json','w'),ensure_ascii=False)
