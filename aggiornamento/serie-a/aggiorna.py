"""Aggiorna la stagione di Serie A in corso (campionato e Coppa Italia) in serie-a-archivio/index.html.

Fonte: API JSON di legabasket.it, con 2 secondi tra una richiesta e l'altra (crawl-delay del sito).
Riscarica solo le stagioni ancora aperte e quella che dovrebbe essere iniziata in base alla data.
"""
import sys, os, json, datetime, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from comune import Pagina, dl, oggi, sostituisci_stagione
import lfetch_get as G

def run(script, *args):
    subprocess.run([sys.executable, os.path.join(HERE, script), *map(str, args)], check=True)

def fetch_cup(y):
    """Calendario e referti della Coppa Italia dell'anno y (stessa logica di lci.py)."""
    CH = [c for c in json.load(open(dl('lba') + '/chs_5.json'))['competitions'] if c['year'] == y]
    for c in CH:
        cid = c['id']
        f = G.get('/championships/get-championships-calendar-by-id', {'id': cid, 'd': 1}, f'ci/cal_{cid}_first.json') or {}
        for dd in (f.get('filters') or {}).get('days') or []:
            d = G.get('/championships/get-championships-calendar-by-id', {'id': cid, 'd': dd['event_serial']}, f"ci/cal_{cid}_{dd['event_serial']}.json") or {}
            for m in d.get('matches') or []:
                if str(m.get('game_status')) == '2':
                    G.get('/championships/get-championships-matches-scores-by-id', {'info': 'true', 'id': m['id']}, f"ci/box/{m['id']}.json")

def main():
    pg = Pagina('serie-a-archivio')
    D = pg.get('let DATA='); C = pg.get('const CLUB='); ALT = pg.get('const ALT=')
    t = datetime.date.today(); y0 = t.year if t.month >= 8 else t.year - 1
    years = sorted({int(s['c'][1:]) for s in D if s.get('live')} | {y0})
    print('Serie A: stagioni da aggiornare', years, flush=True)
    O = dl('lba')
    json.dump(G.get('/championships/get-championships', {'cs_id': 1, 'items': 1000}, '_champs.json'), open(O + '/champs.json', 'w'))
    json.dump(G.get('/championships/get-championships', {'cs_id': 5, 'items': 1000}, '_chs_5.json'), open(O + '/chs_5.json', 'w'))
    CH = json.load(open(O + '/champs.json'))['competitions']
    years = [y for y in years if any(c['year'] == y and c['cserie_code'] == 'A1' for c in CH)]
    for y in years:
        run('lfetch.py', 'teams', y, y); run('lfetch.py', 'cal', y, y); run('lfetch.py', 'box', y, y)
        fetch_cup(y)
    run('lextra.py'); run('llogs.py'); run('lagg.py'); run('lcup.py')
    A = json.load(open(O + '/agg.json'))
    NAMES = json.load(open(os.path.join(HERE, 'club_names.json')))
    for k, v in A['C'].items():
        if k in C: continue
        if v.get('ext'): C[k] = {'n': v['n'], 'cr': None}; continue
        C[k] = {'n': NAMES.get(k) or max(v['names'].items(), key=lambda x: x[1])[0], 'cr': v.get('cr')}
    for s in A['S']:
        if not s['t'] or not any(t_['w'] + t_['l'] for t_ in s['t']):
            print(s['c'], 'nessuna gara giocata: salto'); continue
        for t_ in s['t']: t_.pop('cup', None)
        print(s['c'], 'campionato', sostituisci_stagione(D, s), 'in corso' if s['live'] else 'chiusa', flush=True)
    CUPD = ALT['alt'][0]['D']
    for s in json.load(open(O + '/cup.json')):
        if int(s['c'][1:]) not in years: continue
        s['nomv'] = 1; s['comp'] = ''
        for t_ in s['t']:
            if t_['c'] not in C: C[t_['c']] = {'n': NAMES.get(t_['c']) or t_['n'], 'cr': None}
        print(s['c'], 'Coppa Italia', sostituisci_stagione(CUPD, s), flush=True)
    CUPD.sort(key=lambda s: s['c'])
    pg.set('let DATA=', D); pg.set('const CLUB=', C); pg.set('const ALT=', ALT); pg.set('const GEN=', oggi()); pg.save()

if __name__ == '__main__':
    main()
