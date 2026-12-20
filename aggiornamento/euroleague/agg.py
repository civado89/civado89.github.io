import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
import json, os, glob, re, sys
from collections import defaultdict
EL=dl('el')
def nice(n):
    if not n: return n
    if ',' in n:
        a,b=n.split(',',1); b=b.strip(); a=a.strip()
        b=re.sub(r'^(J\.?R\.?)$','J.R.',b,flags=re.I)
        if b=='J.R.': return 'J.R. '+' '.join(x[:1].upper()+x[1:].lower() for x in a.split())
        n=b+' '+a
    def cap(w):
        if not w: return w
        if w.upper().replace('.','') in ('AJ','TJ','CJ','DJ','JJ','JP','JC','PJ','RJ','KC','JT','DJ','BJ','OJ','JB','JD','CB','DT'): return w.upper().replace('.','')
        wl=w.lower()
        if wl in ('jr.','jr','sr.','ii','iii','iv'): return {'jr.':'Jr.','jr':'Jr.','sr.':'Sr.'}.get(wl,wl.upper())
        s='-'.join(p[:1].upper()+p[1:] for p in wl.split('-'))
        s="'".join(p[:1].upper()+p[1:] if i else p for i,p in enumerate(s.split("'")))
        if s.startswith('Mc') and len(s)>2: s='Mc'+s[2].upper()+s[3:]
        return s
    return ' '.join(cap(w) for w in n.split())
PH={'RS':1,'TS':2,'PI':2.5,'PO':3,'FF':4}
out={'seasons':[]}
for sd in sorted(glob.glob(EL+'/E*')):
    sc=os.path.basename(sd); y=int(sc[1:])
    games={g['code']:g for g in json.load(open(sd+'/games.json'))}
    teams={}; players=defaultdict(dict)
    ff=[]
    for f in glob.glob(sd+'/*.json'):
        b=os.path.basename(f)
        if not b[:-5].isdigit(): continue
        code=int(b[:-5]); g=games.get(code); box=json.load(open(f))
        if not g: continue
        ph=g['phaseType']['code']
        if ph=='FF': ff.append(g)
        for side,gs,os_ in (('local','home','away'),('road','away','home')):
            T=box.get(side) or {}
            tc=g[gs]['code']
            t=teams.setdefault(tc,{'code':tc,'name':g[gs]['name'],'w':0,'l':0,'phase':0,'coaches':defaultdict(int),'crest':(g[gs].get('imageUrls') or {}).get('crest')})
            t['name']=g[gs]['name'] or t['name']
            my,opp=g[gs]['score'],g[os_]['score']
            if my is not None and opp is not None:
                k_='w' if my>opp else 'l'; t[k_]+=1
                t.setdefault('phw',{}).setdefault(ph,{'w':0,'l':0})[k_]+=1
            t['phase']=max(t['phase'],PH.get(ph,1))
            t.setdefault('dates',set()).add(g['date'])
            c=(T.get('coach') or {}).get('name')
            if c: t['coaches'][nice(c)]+=1
            for pe in T.get('players') or []:
                st=pe['stats']; pl=pe['player']; per=pl['person']
                if st.get('timePlayed') is None: continue
                pc=per['code']
                p=players[tc].setdefault(pc,{'id':pc,'n':nice(per.get('name')),'pos':pl.get('positionName'),'h':per.get('height'),'nat':(per.get('country') or {}).get('code'),'by':(per.get('birthDate') or '')[:4],'no':pl.get('dorsal'),
                    'gp':0,'gs':0,'sec':0,'pts':0,'reb':0,'ast':0,'pir':0,'stl':0,'blk':0,'fg3a':0,'fg3m':0,'oreb':0})
                if st['timePlayed']<=0 and not st.get('startFive'): continue
                p['gp']+=1; p['gs']+=1 if st.get('startFive') else 0
                p.setdefault('_g',[]).append((g['date'],1 if st.get('startFive') else 0,st['timePlayed']))
                q_=p.setdefault('ph',{}).setdefault(ph,{'gp':0,'gs':0,'sec':0,'pts':0,'reb':0,'ast':0,'pir':0,'fg3a':0,'fg3m':0})
                q_['gp']+=1; q_['gs']+=1 if st.get('startFive') else 0
                for a_,b_ in (('sec','timePlayed'),('pts','points'),('reb','totalRebounds'),('ast','assistances'),('pir','valuation'),('fg3a','fieldGoalsAttempted3'),('fg3m','fieldGoalsMade3')): q_[a_]+=st[b_]
                p['sec']+=st['timePlayed']; p['pts']+=st['points']; p['reb']+=st['totalRebounds']; p['ast']+=st['assistances']
                p['pir']+=st['valuation']; p['stl']+=st['steals']; p['blk']+=st['blocksFavour']; p['fg3a']+=st['fieldGoalsAttempted3']; p['fg3m']+=st['fieldGoalsMade3']; p['oreb']+=st['offensiveRebounds']
                if pl.get('positionName'): p['pos']=pl['positionName']
                if per.get('height'): p['h']=per['height']
    champ=runner=None
    if not ff:
        fs=[g for g in games.values() if (g['group']['name'] or '').endswith('Final') and 'Round' not in g['group']['name'] and 'Semi' not in g['group']['name'] and 'Quarter' not in g['group']['name'] and g['home']['score'] is not None]
        if fs:
            from collections import Counter
            wc=Counter((g['home']['code'] if g['home']['score']>g['away']['score'] else g['away']['code']) for g in fs)
            (champ,_),=wc.most_common(1); runner=[c for c in {fs[0]['home']['code'],fs[0]['away']['code']} if c!=champ][0]
    if ff:
        ff.sort(key=lambda g:g['date']); fin=[g for g in ff if 'CHAMP' in (g['group']['name'] or '').upper() or 'FINAL' == (g['group']['name'] or '').upper().replace('GROUP ','')]
        fin=fin[-1] if fin else ff[-1]
        h,a=fin['home'],fin['away']
        if h['score'] is not None and a['score'] is not None:
            champ,runner=(h['code'],a['code']) if h['score']>a['score'] else (a['code'],h['code'])
    tl=[]
    for tc,t in teams.items():
        ps=[p for p in players[tc].values() if p['gp']>0]
        ds=sorted(t.pop('dates',set())); cut=ds[int(len(ds)*2/3)] if ds else ''
        t['lg']=sum(1 for d in ds if d>=cut)
        for p in ps:
            L=[x for x in p.pop('_g',[]) if x[0]>=cut]
            p['lgs']=sum(x[1] for x in L); p['lgp']=len(L); p['lsec']=round(sum(x[2] for x in L),1); p['lg']=t['lg']
        for p in ps:
            for k in ('sec','pts','reb','ast','pir','stl','blk','fg3a','fg3m','oreb'): p[k]=round(p[k],1)
        t['coaches']=[c for c,_ in sorted(t['coaches'].items(),key=lambda x:-x[1])]
        t['players']=sorted(ps,key=lambda p:-p['sec'])
        t['res']='C' if tc==champ else 'F' if tc==runner else {4:'FF',3:'PO',2.5:'PI',2:'TS',1:'RS',0:'RS'}[t['phase']]
        del t['phase']; tl.append(t)
    tl.sort(key=lambda t:(-t['w']/(max(1,t['w']+t['l']))))
    out['seasons'].append({'code':sc,'label':f"{y}-{str(y+1)[2:]}",'teams':tl,'live':champ is None})
    print(sc,len(tl),'teams',sum(len(t['players']) for t in tl),'players','champ',champ,file=sys.stderr)
json.dump(out,open(dl()+'/agg.json','w'),ensure_ascii=False)
