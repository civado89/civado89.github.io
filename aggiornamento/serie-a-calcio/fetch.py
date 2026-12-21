# Scarica da ESPN (API pubblica site.api.espn.com) calendario e distinte della Serie A, stagione per stagione
import json, os, sys, time, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
R=dl('sa','raw'); os.makedirs(R+'/m',exist_ok=True)
B='https://site.api.espn.com/apis/site/v2/sports/soccer/'
def curl(url):
    for k in range(5):
        try:
            d=subprocess.run(['curl','-sf','--compressed','-m','60',url],capture_output=True,check=True).stdout
            return json.loads(d)
        except Exception as e:
            time.sleep(2+4*k)
    return None
def trim_roster(p):
    q={k:p.get(k) for k in ('starter','jersey','subbedIn','subbedOut','formationPlace') if k in p}
    a=p.get('athlete') or {}; q['id']=a.get('id'); q['n']=a.get('displayName'); q['pos']=(p.get('position') or {}).get('abbreviation')
    for k in ('subbedInFor','subbedOutFor'):
        if p.get(k): q[k]=(p[k].get('athlete') or {}).get('id')
    pl=[]
    for x in p.get('plays') or []:
        pl.append({k:v for k,v in x.items() if v not in (False,None) and k!='clock'}|{'t':x.get('clock',{}).get('displayValue')})
    if pl: q['plays']=pl
    return q
def trim(d):
    h=d.get('header',{}); c=(h.get('competitions') or [{}])[0]
    o={'id':h.get('id'),'season':h.get('season'),'date':c.get('date'),'status':c.get('status',{}).get('type',{}).get('name'),
       'comp':[{'id':t['id'],'ha':t.get('homeAway'),'name':t['team'].get('displayName'),'score':t.get('score'),'winner':t.get('winner'),
                'shootout':t.get('shootoutScore')} for t in c.get('competitors',[])],
       'note':[n.get('headline') for n in c.get('notes',[])]}
    o['rosters']=[{'team':r['team']['id'],'ha':r.get('homeAway'),'formation':r.get('formation'),'roster':[trim_roster(p) for p in r.get('roster',[])]} for r in d.get('rosters',[])]
    ke=[]
    for e in d.get('keyEvents',[]) or []:
        t=e.get('type',{}).get('type')
        if t in ('kickoff','halftime','end-regular-time','start-2nd-half','end-extra-time'): continue
        ke.append({'type':t,'t':e.get('clock',{}).get('displayValue'),'period':e.get('period',{}).get('number'),'team':(e.get('team') or {}).get('id'),
                   'p':[x['athlete']['id'] for x in e.get('participants',[]) if x.get('athlete')],'text':e.get('text')})
    o['ke']=ke
    gi=d.get('gameInfo',{}); o['venue']=(gi.get('venue') or {}).get('fullName'); o['att']=gi.get('attendance')
    o['ref']=[x.get('displayName') for x in gi.get('officials',[])[:1]]
    return o
def season_events(lg,y):
    """y = anno di inizio stagione"""
    d=curl(f'{B}{lg}/scoreboard?dates={y}1001')
    if not d: return []
    cal=d['leagues'][0].get('calendar',[])
    days=sorted({c[:10].replace('-','') for c in cal if isinstance(c,str)})
    ev={}
    def day(x):
        j=curl(f'{B}{lg}/scoreboard?dates={x}')
        return (j or {}).get('events',[])
    with ThreadPoolExecutor(6) as ex:
        for es in ex.map(day,days):
            for e in es: ev[e['id']]=e
    return list(ev.values())
def fetch_season(lg,y,force=False):
    fn=f'{R}/{lg}_{y}.json'
    if os.path.exists(fn) and not force: evs=json.load(open(fn))
    else:
        evs=season_events(lg,y); json.dump(evs,open(fn,'w'))
    todo=[e['id'] for e in evs if e['competitions'][0]['status']['type'].get('completed') and (force or not os.path.exists(f"{R}/m/{e['id']}.json"))]
    def one(i):
        d=curl(f'{B}{lg}/summary?event={i}')
        if d:
            try: json.dump(trim(d),open(f'{R}/m/{i}.json','w'))
            except Exception as e: print('err',i,e); return False
        return d is not None
    with ThreadPoolExecutor(6) as ex: ok=sum(ex.map(one,todo))
    print(lg,y,len(evs),'gare,',ok,'/',len(todo),'scaricate',flush=True)
if __name__=='__main__':
    lg=sys.argv[1]; ys=[int(a) for a in sys.argv[2:]]
    for y in ys: fetch_season(lg,y)
