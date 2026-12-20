import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl
import json,os,sys,time,urllib.request,urllib.parse
B="https://www.legabasket.it/api"
O=dl('lba')
last=[0]
def get(path,q,fn):
    fp=os.path.join(O,fn)
    if os.path.exists(fp):
        return json.load(open(fp))
    os.makedirs(os.path.dirname(fp),exist_ok=True)
    u=B+path+"?"+urllib.parse.urlencode(q)
    for i in range(4):
        w=2.05-(time.time()-last[0])
        if w>0: time.sleep(w)
        last[0]=time.time()
        try:
            req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (archive research)","Accept":"application/json"})
            with urllib.request.urlopen(req,timeout=40) as r: d=json.load(r)
            json.dump(d,open(fp,"w"),ensure_ascii=False); return d
        except Exception as e:
            print("ERR",u,e,flush=True); time.sleep(3*(i+1))
    return None
CH=json.load(open(O+"/champs.json"))["competitions"]
Y0,Y1=int(sys.argv[2]),int(sys.argv[3])
stage=sys.argv[1]
for y in range(Y0,Y1+1):
    if stage=="teams":
        T=get("/teams/get-teams",{"items":50,"year":y},f"{y}/teams.json")
        for t in T["teams"]:
            get("/teams/get-team-players-stats",{"cs_id":1,"id":t["id"],"s":y},f"{y}/stats_{t['id']}.json")
            get("/teams/get-team-roster",{"id":t["id"]},f"{y}/roster_{t['id']}.json")
        print(y,"teams",len(T["teams"]),flush=True)
    if stage=="cal":
        for c in [c for c in CH if c["year"]==y and c["cserie_code"]=="A1"]:
            first=get("/championships/get-championships-calendar-by-id",{"id":c["id"],"d":1 if c["ctype_code"]=="RS" else 1001},f"{y}/cal_{c['id']}_first.json")
            for dd in first["filters"]["days"]:
                get("/championships/get-championships-calendar-by-id",{"id":c["id"],"d":dd["event_serial"]},f"{y}/cal_{c['id']}_{dd['event_serial']}.json")
        print(y,"cal",flush=True)
    if stage=="box":
        for c in [c for c in CH if c["year"]==y and c["cserie_code"]=="A1" and c["ctype_code"]=="RS"]:
            first=json.load(open(f"{O}/{y}/cal_{c['id']}_first.json"))
            days=sorted(dd["event_serial"] for dd in first["filters"]["days"] if any(str(m["game_status"])=="2" for m in (json.load(open(f"{O}/{y}/cal_{c['id']}_{dd['event_serial']}.json"))["matches"] or [])))
            n=len(days); pick=set(days[-8:])|{days[0],days[n//2]}
            for s in sorted(pick):
                cal=json.load(open(f"{O}/{y}/cal_{c['id']}_{s}.json"))
                for m in cal["matches"] or []:
                    if str(m["game_status"])=="2": get("/championships/get-championships-matches-scores-by-id",{"info":"true","id":m["id"]},f"{y}/box/{m['id']}.json")
        print(y,"box",flush=True)
    if stage=="rank":
        for c in [c for c in CH if c["year"]==y and c["cserie_code"]=="A1" and c["ctype_code"]=="RS"]:
            first=json.load(open(f"{O}/{y}/cal_{c['id']}_first.json"))
            days=sorted(dd["event_serial"] for dd in first["filters"]["days"] if any(str(m["game_status"])=="2" for m in (json.load(open(f"{O}/{y}/cal_{c['id']}_{dd['event_serial']}.json"))["matches"] or [])))
            if days: get("/championships/get-championship-ranking",{"id":c["id"],"d":days[-1]},f"{y}/rank_{c['id']}.json")
        print(y,"rank",flush=True)
