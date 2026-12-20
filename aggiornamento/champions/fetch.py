import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl, oggi
# Scarica dall'API UEFA: elenco gare per stagione, formazioni ed eventi per ogni gara (fase finale)
import json, os, sys, time, subprocess
R=dl('ucl','raw'); os.makedirs(R,exist_ok=True)
B='https://match.uefa.com/v5/'
def get(url,fn):
    if os.path.exists(fn) and os.path.getsize(fn)>2: return json.load(open(fn))
    for k in range(4):
        try:
            d=subprocess.run(['curl','-sf','-m','60',url],capture_output=True,check=True).stdout; j=json.loads(d); open(fn,'wb').write(d); return j
        except Exception as e:
            print('retry',url,e); time.sleep(3+5*k)
    return None
def season(y):
    out=[];o=0
    while True:
        d=get(f'{B}matches?competitionId=1&seasonYear={y}&limit=500&offset={o}&order=ASC',f'{R}/s{y}_{o}.json')
        out+=d or []
        if not d or len(d)<500: break
        o+=500
    return out
if __name__=='__main__':
    ys=[int(a) for a in sys.argv[1:]] or range(1998,2028)
    for y in ys:
        ms=season(y)
        main=[m for m in ms if m.get('competitionPhase')=='TOURNAMENT' and m.get('status')=='FINISHED']
        os.makedirs(f'{R}/m',exist_ok=True)
        for m in main:
            i=m['id']
            get(f'{B}matches/{i}/lineups',f'{R}/m/{i}_l.json')
            get(f'{B}matches/{i}/events?filter=LINEUP&offset=0&limit=500&order=ASC',f'{R}/m/{i}_e.json')
        print(y,len(ms),len(main),flush=True)
