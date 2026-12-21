# Scheda ESPN di ogni giocatore: data di nascita, cittadinanza, altezza, ruolo
import json, os, glob, subprocess, time, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
R=dl('sa','raw'); A=R+'/ath'; os.makedirs(A,exist_ok=True)
def ids():
    s=set()
    for f in glob.glob(R+'/m/*.json'):
        for r in json.load(open(f))['rosters']:
            for p in r['roster']:
                if p.get('id'): s.add(p['id'])
    return s
def one(i):
    fn=f'{A}/{i}.json'
    if os.path.exists(fn): return 1
    for k in range(4):
        try:
            d=subprocess.run(['curl','-sf','--compressed','-m','40',f'https://site.api.espn.com/apis/common/v3/sports/soccer/athletes/{i}'],capture_output=True,check=True).stdout
            a=json.loads(d)['athlete']
            json.dump({k:a.get(k) for k in ('id','firstName','lastName','displayName','fullName','displayDOB','citizenship','citizenshipCountry','displayHeight','position','displayBirthPlace')},open(fn,'w'))
            return 1
        except Exception: time.sleep(2+3*k)
    return 0
if __name__=='__main__':
    L=sorted(ids()); print(len(L),'giocatori',flush=True)
    with ThreadPoolExecutor(8) as ex: print(sum(ex.map(one,L)),'schede')
