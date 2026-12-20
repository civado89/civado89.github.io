import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
# tesseramenti ufficiali (giocatori e allenatori) per club e stagione: date di inizio e fine
import json,os,glob,urllib.request,time,concurrent.futures as cf
EL=dl('el')
def get(u):
    for i in range(4):
        try:
            with urllib.request.urlopen(u,timeout=40) as r: return json.load(r)
        except Exception as e: err=e; time.sleep(2*(i+1))
    print('ERR',u,err,flush=True); return None
jobs=[]
for sd in sorted(glob.glob(EL+'/E*')):
    sc=os.path.basename(sd); g=json.load(open(sd+'/games.json'))
    clubs={x[s]['code'] for x in g for s in ('home','away') if x[s].get('code')}
    for c in clubs:
        f=f'{sd}/people_{c}.json'
        if not os.path.exists(f): jobs.append((sc,c,f))
def one(j):
    sc,c,f=j; d=get(f'https://feeds.incrowdsports.com/provider/euroleague-feeds/v2/competitions/E/seasons/{sc}/clubs/{c}/people')
    if d is not None: json.dump(d,open(f,'w'))
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(one,jobs))
print('people',len(jobs),flush=True)
