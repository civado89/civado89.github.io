import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
import json,os,glob,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lfetch_get as G
O=dl('lba')
known={}
for f in glob.glob(O+'/*/roster_*.json'):
    d=json.load(open(f))
    for p in d.get('players') or []:
        k=known.setdefault(p['id'],[0,0])
        if (p.get('player_role') or '').strip('- '): k[0]=1
        if p.get('height'): k[1]=1
need=set()
for f in glob.glob(O+'/*/stats_*.json'):
    for p in json.load(open(f)).get('players') or []:
        if (p.get('played_matches') or 0)>0 and known.get(p['player_id'],[0,0])!=[1,1]: need.add(p['player_id'])
print(len(need),flush=True)
out={}
for pid in sorted(need):
    d=G.get('/players/get-player-by-id',{'id':pid},f'players/{pid}.json')
    p=(d or {}).get('player') or {}
    out[pid]={'player_role':p.get('player_role_description'),'height':p.get('height'),'country':p.get('player_alpha3'),'birth_date':p.get('birth_date')}
json.dump(out,open(O+'/players_extra.json','w'),ensure_ascii=False)
print('extra done',len(out),flush=True)
