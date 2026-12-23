import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
# Coppa Italia (Final Eight): dataset parallelo a agg.json per la Serie A
import json,os,glob,re,sys
from collections import defaultdict,Counter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.argv=[sys.argv[0]]
import importlib.util
O=dl('lba')
def L(f):
    try: return json.load(open(f))
    except Exception: return None
# riusa BIO, pscore, pname dal modulo di aggregazione senza rieseguirlo: copia delle funzioni
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lagg.py')).read()
head=src.split('def season_label')[0]
G={'__file__':os.path.join(os.path.dirname(os.path.abspath(__file__)),'lagg.py')}
exec(head,G)
slots=G['slots']; basket=G['basket']; pname=G['pname']; BIO=G['BIO']
OV=L(os.path.join(os.path.dirname(os.path.abspath(__file__)),'overrides.json')) or {}
CH={c['year']:c for c in L(O+'/chs_5.json')['competitions'] if c['year']>=1997}
REVOKED={2011:'C51',2012:'C51'}
# finali 1997-98 ... 2007-08 da en.wikipedia (Italian Basketball Cup): l'archivio Lega non ha referti
W=[]  # finali 1997-2008 da Wikipedia: servono solo alle edizioni chiuse, già nella pagina
WF={}
for blk in W:
    m=re.search(r'align=center\|(\d{4})–\d\d\s*\n\|\[\[[^|\]]*\|?([^\]]*)\]\]\s*\n\|align=center\|(\d+)&ndash;(\d+)\s*\n\|\[\[[^|\]]*\|?([^\]]*)\]\]',blk)
    if m: WF[int(m.group(1))]=(m.group(2),int(m.group(3)),int(m.group(4)),m.group(5))
def norm(s): return set(re.sub(r'[^a-z0-9 ]',' ',s.lower()).split())-{'basket','pallacanestro','di'}
STG={'Quarti di Finale':'QUARTI','Semifinali':'SEMIFINALI','Finale':'FINALE'}
ORD={'QUARTI':1,'SEMIFINALI':2,'FINALE':3}
RES={'FINALE':'F','SEMIFINALI':'SF','QUARTI':'QF'}
OUT=[]
for y in sorted(CH):
    tj=L(f'{O}/{y}/teams.json')
    if not tj or y not in CH: continue
    teams=tj['teams']; tid2club={t['id']:'C%d'%t['club_id'] for t in teams}; tname={'C%d'%t['club_id']:t['name'] for t in teams}
    cid=CH[y]['id']
    ms=[]
    for f in glob.glob(f'{O}/ci/cal_{cid}_*.json'):
        if f.endswith('_first.json'): continue
        for m in (L(f) or {}).get('matches') or []:
            if str(m.get('game_status'))=='2' and m.get('home_final_score') is not None: ms.append(m)
    ms={m['id']:m for m in ms}; ms=sorted(ms.values(),key=lambda m:m['match_datetime'] or '')
    res={}; T=[]
    if not ms:
        CW=L(O+'/ci_wiki.json') or {}
        wk=CW.get(str(y))
        if not wk or not wk['po']: continue
        ser=wk['po']; W_=Counter();Lo=Counter();best={}
        for st,a,wa,b,wb,gl,win in ser:
            for g in gl:
                hw=g[2]>g[4]; W_[g[1] if hw else g[3]]+=1; Lo[g[3] if hw else g[1]]+=1
            for c in (a,b):
                if ORD.get(st,0)>=ORD.get(best.get(c),-1): best[c]=st
        champ=[x for x in ser if x[0]=='FINALE'][0][6]
        res['po']=sorted(ser,key=lambda s_:ORD.get(s_[0],9))
        res['note']="Per le edizioni fino al 2008 l'archivio della Lega non conserva i referti della Coppa Italia: qui ci sono solo i risultati del tabellone (fonte: Wikipedia in italiano"+(", eliminatorie dei quarti con andata e ritorno" if y<1999 else "")+"). Statistiche, quintetti e depth chart non sono disponibili."
        for c in sorted(best):
            T.append({'c':c,'n':wk['names'].get(c,c),'w':W_[c],'l':Lo[c],'r':'C' if c==champ else RES.get(best[c],'QF'),'co':[],'p':[],'mv':None})
        OUT.append({'c':f'A{y}','l':f"{y}-{str(y+1)[2:]}",'live':False,'src':'lba','comp':'Coppa Italia','t':T,'res':res,'nodata':1})
        print(y,'WIKI',len(ser),'serie','vince',champ,file=sys.stderr)
        continue
    code=lambda tid:tid2club.get(tid,'X%d'%tid)
    W_=Counter();Lo=Counter();best={};ser=[]
    stats=defaultdict(dict);coaches=defaultdict(Counter);ng=Counter()
    for m in ms:
        st=STG.get(m.get('day_name') or m.get('_day') or '', (m.get('day_name') or '').upper())
        h,v=code(m['h_team_id']),code(m['v_team_id'])
        hs,vs=m['home_final_score'],m['visitor_final_score']; win=h if hs>vs else v
        W_[win]+=1; Lo[v if win==h else h]+=1; ng[h]+=1; ng[v]+=1
        ser.append([st,h,1 if win==h else 0,v,1 if win==v else 0,[[(m['match_datetime'] or '')[:10],h,hs,v,vs]],win])
        for c in (h,v):
            if ORD.get(st,0)>=ORD.get(best.get(c),-1): best[c]=st
        b=L(f"{O}/ci/box/{m['id']}.json") or {}
        for side,tk,ck in (('ht','h_team_id','home'),('vt','v_team_id','visitor')):
            tc=code(m[tk])
            ce=(b.get('coaches_extra') or {}).get(ck)
            if ce: coaches[tc][pname(ce.get('name'),ce.get('surname'))]+=1
            for r in ((b.get('scores') or {}).get(side) or {}).get('rows') or []:
                if not r.get('player_id'): continue
                if not ((r.get('sec') or 0)>0 or str(r.get('sf'))=='1'): continue
                p=stats[tc].setdefault(r['player_id'],{'id':str(r['player_id']),'n':pname(r.get('player_name'),r.get('player_surname')),'no':r.get('player_num') or '','gp':0,'gs':0,'sec':0,'pts':0,'reb':0,'ast':0,'pir':0,'blk':0,'fg3a':0,'fg3m':0,'oreb':0})
                p['gp']+=1; p['gs']+=1 if str(r.get('sf'))=='1' else 0; p['sec']+=r.get('sec') or 0
                for k,kk in (('pts','pun'),('reb','rimbalzi_t'),('ast','ass'),('pir','val_lega'),('blk','stoppate_dat'),('fg3a','t3_t'),('fg3m','t3_r'),('oreb','rimbalzi_o')): p[k]+=r.get(kk) or 0
    fin=[s for s in ser if s[0]=='FINALE']; champ=fin[0][6] if fin else None
    res['po']=sorted(ser,key=lambda s:ORD.get(s[0],9))
    if REVOKED.get(y): res['note']="Coppa Italia revocata a Siena dalla Federazione il 7 ottobre 2016 insieme agli scudetti; il trofeo non è stato riassegnato."
    for tc in sorted(ng):
        ro={}
        tid=[t['id'] for t in teams if 'C%d'%t['club_id']==tc]
        if tid: ro=L(f"{O}/{y}/roster_{tid[0]}.json") or {}
        rmap={p['id']:p for p in ro.get('players') or []}
        ps=[]
        for pid,q in stats[tc].items():
            rp=rmap.get(pid,{}); b=BIO.get(pid,{})
            role=(rp.get('player_role') or '').strip().lower() or (b['roles'].most_common(1)[0][0] if b.get('roles') else '')
            q.update({'role':role,'pos':role,'h':rp.get('height') or b.get('h') or 0,'nat':rp.get('country') or b.get('nat') or '','by':(rp.get('birth_date') or '')[:4] or b.get('by',''),
                      'lgs':q['gs'],'lgp':q['gp'],'lsec':q['sec'],'lg':ng[tc]})
            if q['sec']<=0: q['sec']=60
            ps.append(q)
        if ps:
            basket.prepara(ps,'lba',O+'/ruoli_lba.json')
            slots.assign(ps)
            for q in ps:
                k=f"A{y}/{tc}/{q['n']}"
                if k in OV: q['slot']=OV[k]; q['ovr']=1
            slots.sistema_corretti(ps,{id(q) for q in ps if q.get('ovr')})
        ps.sort(key=lambda q:-q['sec'])
        def pack(p):
            g=p['gp']
            return [p['id'],p['n'],'',p['h'] or 0,p['nat'],p['by'],str(p['no']),g,p['gs'],round(p['sec']/60/g,1),round(p['pts']/g,1),round(p['reb']/g,1),round(p['ast']/g,1),round(p['pir']/g,1),
                    round(p['fg3m']/p['fg3a']*100) if p['fg3a']>=10 else None,p['slot'],p['st'],p['ps'],slots.alts(p),p['role']]
        r='C' if tc==champ else RES.get(best.get(tc),'QF')
        if r=='C' and REVOKED.get(y)==tc: r='CR'
        T.append({'c':tc,'n':tname.get(tc,tc),'w':W_[tc],'l':Lo[tc],'r':r,'co':[c for c,_ in coaches[tc].most_common()],'p':[pack(p) for p in ps],'mv':None})
    OUT.append({'c':f'A{y}','l':f"{y}-{str(y+1)[2:]}",'live':champ is None,'src':'lba','comp':'Coppa Italia','t':T,'res':res})
    print(y,len(ms),'gare',len(T),'squadre','vince',champ,file=sys.stderr)
json.dump(OUT,open(O+'/cup.json','w'),ensure_ascii=False)
