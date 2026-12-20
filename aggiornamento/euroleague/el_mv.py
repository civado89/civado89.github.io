import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
# movimenti in corso di stagione EuroLeague: tesseramenti ufficiali incrociati con le presenze in partita
import json,os,glob,re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'agg.py')).read()
exec(src[src.index('def nice'):src.index('PH=')])
EL=dl('el'); OUT={}
for sd in sorted(glob.glob(EL+'/E*')):
    sc=os.path.basename(sd); games={g['code']:g for g in json.load(open(sd+'/games.json'))}
    tdates={};app={};names={};coach={}
    for f in glob.glob(sd+'/*.json'):
        b=os.path.basename(f)[:-5]
        if not b.isdigit(): continue
        g=games.get(int(b))
        if not g: continue
        box=json.load(open(f)); d=g['date'][:10]
        for side,gs in (('local','home'),('road','away')):
            T=box.get(side) or {}; tc=g[gs]['code']
            tdates.setdefault(tc,set()).add(d)
            c=(T.get('coach') or {}).get('name')
            if c: coach.setdefault(tc,{}).setdefault(nice(c),[]).append(d)
            for pe in T.get('players') or []:
                st=pe['stats']; pc=pe['player']['person']['code']
                if (st.get('timePlayed') or 0)>0 or st.get('startFive'):
                    app.setdefault(tc,{}).setdefault(pc,[]).append(d); names[pc]=nice(pe['player']['person'].get('name'))
    S={}
    for tc,ds in tdates.items():
        ds=sorted(ds); F,L=ds[0],ds[-1]; K=max(2,round(0.1*len(ds)))
        pf=f'{sd}/people_{tc}.json'
        if not os.path.exists(pf): continue
        peo=json.load(open(pf)) or []
        J={};
        for x in peo:
            if x.get('type')!='J': continue
            pc=x['person']['code']; a=(x.get('startDate') or '')[:10]; e=(x.get('endDate') or '')[:10]
            r=J.setdefault(pc,[a,e]); r[0]=min(r[0],a) if r[0] and a else (r[0] or a); r[1]=max(r[1],e)
        A=[];D=[]
        for pc,ad in (app.get(tc) or {}).items():
            ad=sorted(ad); gp=len(ad)
            if pc not in J: continue
            a,e=J[pc]
            if a and sum(1 for d in ds if d<a)>=K and ad[0]>=a: A.append([pc,names[pc],a,gp])
            if e and sum(1 for d in ds if d>e)>=K and ad[-1]<=e: D.append([pc,names[pc],e,gp])
        C=[]
        for n,cd in sorted((coach.get(tc) or {}).items(),key=lambda x:min(x[1])):
            C.append([n,min(cd) if min(cd)>F else '',max(cd) if max(cd)<L else ''])
        if len(C)>1: pass
        S[tc]={'a':sorted(A,key=lambda x:x[2]),'d':sorted(D,key=lambda x:x[2]),'c':C}
    OUT[sc]=S
    print(sc,len(S),sum(len(v['a']) for v in S.values()),'arrivi',sum(len(v['d']) for v in S.values()),'partenze',sum(1 for v in S.values() if len(v['c'])>1),'cambi panchina')
json.dump(OUT,open(dl()+'/el_mv.json','w'),ensure_ascii=False)
