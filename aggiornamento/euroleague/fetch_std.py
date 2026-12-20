import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
import json,os,glob,urllib.request,time
B="https://feeds.incrowdsports.com/provider/euroleague-feeds"
EL=dl('el')
def get(u):
    for i in range(4):
        try:
            with urllib.request.urlopen(u,timeout=40) as r: return json.load(r)
        except Exception as e: err=e; time.sleep(2)
    raise err
for sd in sorted(glob.glob(EL+'/E*')):
    g=json.load(open(sd+'/games.json')); sc=os.path.basename(sd)
    out={}
    for ph in ('RS','TS'):
        rr=[x['round']['round'] for x in g if x['phaseType']['code']==ph and x.get('status')=='result']
        if not rr: continue
        r=max(rr)
        d=get(f"{B}/v3/competitions/E/seasons/{sc}/rounds/{r}/basicstandings")
        out[ph]={'round':r,'teams':[{'pos':t['position'],'g':t.get('groupName'),'c':t['club']['code'],'w':t['gamesWon'],'l':t['gamesLost'],'pf':t.get('pointsFor'),'pa':t.get('pointsAgainst'),'q':t.get('qualified')} for t in d['teams']]}
    json.dump(out,open(sd+'/standings.json','w'))
    print(sc,{k:(v['round'],len(v['teams'])) for k,v in out.items()})
