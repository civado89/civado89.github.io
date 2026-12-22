"""Aggiorna la stagione EuroLeague in corso nell'archivio (euroleague-archivio/index.html).

Riscarica dal feed ufficiale solo le stagioni ancora aperte (live) e quella che dovrebbe
essere iniziata in base alla data, poi sostituisce quelle stagioni nei dati della pagina.
Le stagioni chiuse restano quelle già presenti nella pagina.
"""
import sys, os, json, datetime, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'ruoli'))
from comune import Pagina, dl, oggi, sostituisci_stagione

def run(script, *args):
    subprocess.run([sys.executable, os.path.join(HERE, script), *map(str, args)], check=True)

def main():
    pg = Pagina('euroleague-archivio')
    D = pg.get('let DATA='); C = pg.get('const CLUB=')
    t = datetime.date.today(); y0 = t.year if t.month >= 8 else t.year - 1
    years = sorted({int(s['c'][1:]) for s in D if s.get('live') and s.get('src') == 'api'} | {y0})
    print('EuroLeague: stagioni da aggiornare', years, flush=True)
    for y in years: run('fetch.py', y, y)
    run('fetch_std.py'); run('el_people.py'); run('agg.py'); run('el_mv.py')
    import slots, basket
    from slots import assign
    from results import results
    for s in D:
        for tm in s['t']:
            for x in tm['p']:
                if x[3]: slots.HEIGHT[x[0]] = max(slots.HEIGHT.get(x[0], 0), x[3])
    d = json.load(open(dl() + '/agg.json'))
    for s in d['seasons']:
        for tm in s['teams']:
            for p in tm['players']:
                if p.get('h'): slots.HEIGHT[p['id']] = max(slots.HEIGHT.get(p['id'], 0), p['h'])
    slots.pscore = basket.punteggi('el', slots.HEIGHT)
    OV = json.load(open(os.path.join(HERE, 'overrides.json')))
    MV = json.load(open(dl() + '/el_mv.json'))

    def pack(p):
        gp = p['gp']
        return [p['id'], p['n'], {'Guard': 'G', 'Forward': 'F', 'Center': 'C'}.get(p['pos'], ''), p['h'] or slots.HEIGHT.get(p['id'], 0), p['nat'] or '', p['by'] or '', p['no'] or '', gp, p['gs'],
                round(p['sec'] / 60 / gp, 1), round(p['pts'] / gp, 1), round(p['reb'] / gp, 1), round(p['ast'] / gp, 1), round(p['pir'] / gp, 1),
                round(p['fg3m'] / p['fg3a'] * 100) if p['fg3a'] >= 10 else None, p['slot'], p['st'], p['ps'], slots.alts(p)]

    def phases(tm):
        if len(tm.get('phw') or {}) < 2: return None
        out = {}
        for ph, wl in tm['phw'].items():
            rows = []
            for i, p in enumerate(tm['players']):
                q = (p.get('ph') or {}).get(ph)
                if not q or not q['gp']: continue
                g = q['gp']
                rows.append([i, g, q['gs'], round(q['sec'] / 60 / g, 1), round(q['pts'] / g, 1), round(q['reb'] / g, 1), round(q['ast'] / g, 1), round(q['pir'] / g, 1), round(q['fg3m'] / q['fg3a'] * 100) if q['fg3a'] >= 10 else None])
            out[ph] = {'w': wl['w'], 'l': wl['l'], 'p': rows}
        return out

    for s in d['seasons']:
        if not s['teams']:
            print(s['code'], 'nessuna gara giocata: salto'); continue
        T = []
        for tm in s['teams']:
            basket.prepara(tm['players'], 'el', dl() + '/ruoli_el.json')
            assign(tm['players'])
            for p in tm['players']:
                k = f"{s['code']}/{tm['code']}/{p['n']}"
                if k in OV: p['slot'] = OV[k]; p['ovr'] = 1
            slots.sistema_corretti(tm['players'], {id(p) for p in tm['players'] if p.get('ovr')})
            old = C.get(tm['code']) or {}
            C[tm['code']] = {'n': old.get('n') or tm['name'], 'cr': tm['crest'] or old.get('cr')}
            T.append({'c': tm['code'], 'n': tm['name'], 'w': tm['w'], 'l': tm['l'], 'r': tm['res'], 'co': tm['coaches'], 'p': [pack(p) for p in tm['players']],
                      'mv': MV.get(s['code'], {}).get(tm['code']), 'ph': phases(tm)})
        new = {'c': s['code'], 'l': s['label'], 'live': s['live'], 'src': 'api', 'comp': '', 't': T, 'res': results(s['code']),
               'mvnote': "Arrivi e partenze: date ufficiali di tesseramento EuroLeague, contati solo se il giocatore ha saltato almeno il 10% delle gare prima di arrivare o dopo essere partito (e ha giocato dopo l'arrivo o prima della partenza). Allenatori: prima e ultima gara in panchina."}
        print(s['code'], sostituisci_stagione(D, new), len(T), 'squadre', 'in corso' if s['live'] else 'chiusa', flush=True)
    pg.set('let DATA=', D); pg.set('const CLUB=', C); pg.set('const GEN=', oggi()); pg.save()

if __name__ == '__main__':
    main()
