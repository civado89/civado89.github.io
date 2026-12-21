"""Carriere da Wikipedia per i giocatori abbinati in wd.json -> ~/dl/sa/car/{id}.json"""
import sys, os, json, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import careers
H = careers.H
WD = json.load(open(sys.argv[1] if len(sys.argv) > 1 else H + '/wd.json'))
todo = [u for u, v in WD.items() if v and (v.get('en') or v.get('it')) and not os.path.exists(f'{H}/car/{u}.json')]
print(len(todo), 'da scaricare', flush=True)
def one(u):
    try: res = careers.career(WD[u])
    except Exception as e: res = {'src': None, 'club': None, 'nat': None, 'err': str(e)}
    res['wd'] = WD[u]['q']
    json.dump(res, open(f'{H}/car/{u}.json', 'w'), ensure_ascii=False)
with cf.ThreadPoolExecutor(3) as ex:
    for k, _ in enumerate(ex.map(one, todo)):
        if k % 250 == 0: print(k, flush=True)
print('fine', flush=True)
