import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
# log partita per partita dei giocatori usciti dal roster finale (candidati a "partiti in corso di stagione")
import json,os,glob,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lfetch_get as G
O=dl('lba')
todo=[]
for f in sorted(glob.glob(O+'/*/stats_*.json')):
    y,tid=f.split('/')[-2],f.split('_')[-1][:-5]
    rf=f'{O}/{y}/roster_{tid}.json'
    ro=json.load(open(rf)) if os.path.exists(rf) else {}
    rids={p['id'] for p in ro.get('players') or []}
    for p in json.load(open(f)).get('players') or []:
        gp=p.get('played_matches') or 0
        if gp>0 and p['player_id'] not in rids and (gp>=4 or (p.get('played_minutes_sum') or 0)/gp>=10):
            todo.append((int(y),p['player_id']))
todo=sorted(set(todo)); print(len(todo),flush=True)
for y,pid in todo:
    G.get('/players/get-player-matches',{'cs_id':1,'id':pid,'s':y},f'{y}/pm_{pid}.json')
print('logs done',flush=True)
