"""Giocatori Transfermarkt (1995-2001) su Wikidata con l'ID Transfermarkt (P2446): voce Wikipedia, nascita, cittadinanza
(codice FIFA), altezza, ID ESPN (P3681) per unirli ai giocatori dal 2001. Scrive tm_players.json, tm_names.json e aggiunge
le voci a wd.json con chiave 'tm<id>' (o l'id ESPN)."""
import sys, os, json, glob, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from comune import dl
import wdmatch
H = dl('sa')


def tm_ids(files):
    s = set()
    for f in files:
        for k, v in json.load(open(f)).items():
            if not k.startswith('m'): continue
            for t in v['teams']:
                for x in t['xi'] + t['bench']:
                    if x.get('id') and x['id'].isdigit(): s.add(x['id'])
    return sorted(s)


def main(files):
    ids = tm_ids(files)
    out = {}
    for i in range(0, len(ids), 150):
        vals = ' '.join(f'"{u}"' for u in ids[i:i + 150])
        rows = wdmatch.sparql(f'''SELECT ?u ?p ?en ?it ?h ?lab ?dob ?fifa ?espn WHERE {{ VALUES ?u {{ {vals} }} ?p wdt:P2446 ?u.
          OPTIONAL{{?p rdfs:label ?lab FILTER(lang(?lab)="it")}} OPTIONAL{{?p wdt:P569 ?dob}} OPTIONAL{{?p wdt:P1532 ?c. ?c wdt:P3441 ?fifa}}
          OPTIONAL{{?p wdt:P3681 ?espn}} {wdmatch.SL} }}''')
        for r in rows:
            r = r + [''] * 9
            u = r[0]; d = out.setdefault(u, {'q': r[1].rsplit('/', 1)[-1]})
            wdmatch.sitelinks([r[1], r[1], r[2], r[3], r[4]], d)
            if r[5]: d['lab'] = r[5]
            if r[6]: d['by'] = r[6][:4]
            if r[7] and not d.get('nat'): d['nat'] = r[7]
            if r[8]: d['espn'] = r[8]
        print(i, len(out), flush=True)
    WD0 = json.load(open(H + '/wd.json')) if os.path.exists(H + '/wd.json') else {}
    q2e = {}
    for u, v in WD0.items():
        if v and not u.startswith('tm') and v.get('q'): q2e.setdefault(v['q'], u)
    for v in out.values():   # stesso elemento Wikidata di un giocatore ESPN = stesso giocatore
        if not v.get('espn') and v['q'] in q2e: v['espn'] = q2e[v['q']]
    json.dump(out, open(H + '/tm_players.json', 'w'), ensure_ascii=False)
    json.dump({u: v['lab'] for u, v in out.items() if v.get('lab')}, open(H + '/tm_names.json', 'w'), ensure_ascii=False)
    WD = json.load(open(H + '/wd.json')) if os.path.exists(H + '/wd.json') else {}
    n = 0
    for u, v in out.items():
        k = v.get('espn') or 'tm' + u
        if k in WD and WD[k]: continue
        WD[k] = {x: v[x] for x in ('q', 'en', 'it', 'h') if x in v} | {'via': 'tm'}; n += 1
    json.dump(WD, open(H + '/wd.json', 'w'), ensure_ascii=False)
    print(len(ids), 'giocatori Transfermarkt,', len(out), 'su Wikidata,', sum(1 for v in out.values() if v.get('espn')), 'con ID ESPN,', n, 'aggiunti', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
