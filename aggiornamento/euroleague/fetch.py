import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
import json, os, sys, urllib.request, concurrent.futures as cf, time
B="https://feeds.incrowdsports.com/provider/euroleague-feeds"
OUT=dl('el'); os.makedirs(OUT,exist_ok=True)
def get(u,tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(u,timeout=40) as r: return json.load(r)
        except Exception as e:
            err=e; time.sleep(2*(i+1))
    raise err
def season(y):
    sc=f"E{y}"; d=os.path.join(OUT,sc); os.makedirs(d,exist_ok=True)
    gf=os.path.join(d,"games.json")
    if True:  # l'elenco gare va sempre riscaricato: cambia a ogni giornata
        json.dump(get(f"{B}/v2/competitions/E/seasons/{sc}/games?limit=1000")["data"],open(gf,"w"))
    games=json.load(open(gf))
    todo=[g["code"] for g in games if g.get("status")=="result" and not os.path.exists(os.path.join(d,f"{g['code']}.json"))]
    def one(c):
        try:
            j=get(f"{B}/v3/competitions/E/seasons/{sc}/games/{c}/stats")
            json.dump(j,open(os.path.join(d,f"{c}.json"),"w")); return 0
        except Exception as e: print(sc,c,e,flush=True); return 1
    with cf.ThreadPoolExecutor(12) as ex: fails=sum(ex.map(one,todo))
    print(sc,len(games),"games, fetched",len(todo),"fails",fails,flush=True)
for y in range(int(sys.argv[1]),int(sys.argv[2])+1): season(y)
