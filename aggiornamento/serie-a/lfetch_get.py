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
