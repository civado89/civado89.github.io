"""Aggiorna la Serie A di calcio in corso in serie-a-calcio-archivio/index.html e nelle carriere (carriere/NN.js).

Fonti: API pubblica ESPN (site.api.espn.com) per gare, distinte, classifica e schede giocatore; Wikidata per collegare
il giocatore alla voce Wikipedia; Wikipedia per carriere, lato preferito e allenatori per giornata (it.wikipedia «Serie A AAAA-AAAA»).
Le stagioni chiuse restano quelle già nella pagina; le carriere vengono riscritte solo per i giocatori della stagione.
"""
import sys, os, json, glob, datetime
import concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from comune import Pagina, ROOT, J, dl, oggi, sostituisci_stagione
import fetch, athletes, wdmatch, careers, finish, sa_agg, core

H = dl('sa'); R = dl('sa', 'raw')
CARDIR = os.path.join(ROOT, 'serie-a-calcio-archivio', 'carriere')
NCH = 32
LINEC = {'P': 'GOALKEEPER', 'D': 'DEFENDER', 'C': 'MIDFIELDER', 'A': 'FORWARD'}


def chunk(pid):
    h = 0
    for ch in str(pid): h = (h * 31 + ord(ch)) % NCH
    return h


def load_chunks():
    B = []
    for k in range(NCH):
        t = open(f'{CARDIR}/{k:02d}.js', encoding='utf-8').read()
        B.append(json.loads(t[t.index('{'):t.rindex('}') + 1]))
    return B


def season_ids(y):
    ids = set()
    for m in sa_agg.season_matches(y):
        for r in m['rosters']:
            for p in r['roster']:
                if p.get('id'): ids.add(p['id'])
    return ids


def main():
    pg = Pagina('serie-a-calcio-archivio')
    D = pg.get('let DATA='); CLUB = pg.get('const CLUB=')
    t = datetime.date.today(); y0 = t.year if t.month >= 7 else t.year - 1
    ys = sorted({int(s['c'][1:]) - 1 for s in D if s.get('live')} | {y0})
    print('Serie A calcio: stagioni da aggiornare', [f'{y}-{y + 1}' for y in ys], flush=True)

    # 1. calendario (sempre riscaricato) e distinte delle gare giocate
    for y in ys:
        f = f"{R}/ita.1_{y}.json"
        if os.path.exists(f): os.remove(f)
        fetch.fetch_season('ita.1', y)
        if y + 1 <= y0: fetch.fetch_season('ita.1', y + 1)   # chi è salito l'anno dopo serve per le retrocessioni
    ids = set()
    for y in ys: ids |= season_ids(y)
    print(len(ids), 'giocatori', flush=True)
    if not ids: return

    # 2. schede ESPN, Wikidata, carriere e ruolo da Wikipedia
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(athletes.one, sorted(ids)))
    WD = wdmatch.run(sorted(ids))
    print(sum(1 for u in ids if (WD.get(u) or {}).get('en') or (WD.get(u) or {}).get('it')), 'con voce Wikipedia', flush=True)
    os.makedirs(H + '/car', exist_ok=True)

    def one(u):
        info = WD.get(u)
        if not info or not (info.get('en') or info.get('it')): return
        res = careers.career(info); res['wd'] = info['q']
        json.dump(res, open(f'{H}/car/{u}.json', 'w'), ensure_ascii=False)
    with cf.ThreadPoolExecutor(3) as ex: list(ex.map(one, sorted(ids)))
    WP = finish.wikipos(ids, WD)
    json.dump(WP, open(H + '/wikipos.json', 'w'), ensure_ascii=False)
    core.WP = WP

    # 3. reparto dei giocatori: quello già nella pagina, poi le distinte della stagione, poi Wikipedia
    GP = {}
    for s in D:
        for tm in s['t']:
            for p in tm['p']:
                if p[2] in LINEC: GP[p[0]] = LINEC[p[2]]
    extra = {u: finish.line_from_wiki(WP.get(u)) for u in ids}
    json.dump({u: v for u, v in extra.items() if v and u not in GP}, open(H + '/roles_extra.json', 'w'))
    new = sa_agg.build_roles(ys)
    for u in ids:
        if u in new and u not in GP: GP[u] = new[u]

    # 4. stagioni ricalcolate con gli stessi script dell'archivio
    B = load_chunks()
    CAR = {}
    for u in ids:
        c = finish.ld(f'{H}/car/{u}.json')
        CAR[u] = finish.car_row(c) if c and c.get('club') else B[chunk(u)].get(u)
    for y in ys:
        s, cl = sa_agg.build(y, GP)
        CLUB.update(cl)
        s = finish.finish(s, cl, WD, CAR, y)
        print(s['c'], sostituisci_stagione(D, s), len(s['t']), 'squadre', 'in corso' if s['live'] else 'chiusa', flush=True)
    D.sort(key=lambda s: s['c'])

    # 5. carriere: riscrive solo i blocchi cambiati
    changed = set()
    for u, c in CAR.items():
        if c and B[chunk(u)].get(u) != c: B[chunk(u)][u] = c; changed.add(chunk(u))
    for k in sorted(changed):
        open(f'{CARDIR}/{k:02d}.js', 'w', encoding='utf-8').write('Object.assign(window.CAR,' + J(B[k]) + ');\n')
    print('blocchi carriere riscritti:', len(changed), flush=True)
    pg.set('let DATA=', D); pg.set('const CLUB=', CLUB); pg.set('const GEN=', oggi()); pg.save()


if __name__ == '__main__':
    main()
