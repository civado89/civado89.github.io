"""Lato preferito (wikipos.json) e reparto da Wikipedia per chi non ne ha uno dalle distinte (roles_extra.json)."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import finish
H = finish.H
WD = json.load(open(H + '/wd.json'))
ids = [u for u, v in WD.items() if v]
WP = finish.wikipos(ids, WD)
json.dump(WP, open(H + '/wikipos.json', 'w'), ensure_ascii=False)
ex = {u: finish.line_from_wiki(s) for u, s in WP.items()}
json.dump({u: v for u, v in ex.items() if v}, open(H + '/roles_extra.json', 'w'))
print(len(WP), 'ruoli da Wikipedia,', sum(1 for v in ex.values() if v), 'reparti')
