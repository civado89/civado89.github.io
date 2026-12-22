"""Ruolo dei giocatori di basket (EuroLeague e Serie A) come numero da 1 (PG) a 5 (C).

Il feed EuroLeague dice solo guardia/ala/centro e l'API della Lega usa spesso «ala» generico: stimare
il resto da altezza e statistiche sbagliava spesso. Qui il ruolo parte da quello
DICHIARATO (Wikipedia, Wikidata, basketball-reference per chi ha giocato in NBA, ruolo ufficiale LBA),
raccolto in ruoli_basket.json; altezza e statistiche servono solo a spostarlo un po' nelle singole
stagioni (chi con gli anni è passato da ala piccola ad ala grande) e per chi non ha nessuna fonte.

ruoli_basket.json: {"el"|"lba": {id: [ruolo dichiarato, stima statistica media in carriera]}, "reg": {"el"|"lba": coefficienti}}
"""
import csv, io, json, os, subprocess, time, urllib.parse
from testo import ruoli_da_testo, valore

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'ruoli_basket.json')))
LBA = ['playmaker', 'play/guardia', 'guardia', 'guardia/ala', 'ala', 'ala/centro', 'centro', 'pivot']
WD = {'Q212413': 1, 'Q273199': 2, 'Q308879': 3, 'Q462471': 4, 'Q222052': 5}


def variabili(q, arch):
    """q: pos (G/F/C o ruolo LBA), h, mpg, ppg, rpg, apg, t3 (almeno 10 tiri da tre in stagione)."""
    k = 36 / max(q['mpg'], 3)
    a = min(q['apg'] * k, 10) / 4; r = min(q['rpg'] * k, 16) / 5; pt = q['ppg'] * k / 15
    d = [q['pos'] == x for x in (('G', 'F', 'C', '') if arch == 'el' else LBA)]
    if arch == 'lba': d.append(q['pos'] not in LBA)
    H = (q['h'] - 199) / 8 if q['h'] else 0
    t3 = 1 if q['t3'] else 0
    return [float(x) for x in d] + [H, abs(H) * H, float(not q['h']), a, a * a, r, r * r, t3, t3 * H, a * H, pt]


def stima(q, arch):
    return max(1, min(5, sum(b * x for b, x in zip(T['reg'][arch], variabili(q, arch)))))


def punteggio(pid, q, arch):
    s = stima(q, arch); d = T[arch].get(str(pid))
    if not d: return s
    return max(1, min(5, d[0] + max(-.35, min(.35, .5 * (s - d[1])))))


def righe_aggregate(p):
    """Dai totali di stagione degli aggregatori (sec, pts, reb, ...) alle medie usate da variabili()."""
    gp = max(p['gp'], 1)
    return {'pos': {'Guard': 'G', 'Forward': 'F', 'Center': 'C'}.get(p['pos'], p['pos'] or ''), 'h': p.get('h') or 0,
            'mpg': p['sec'] / 60 / gp, 'ppg': p['pts'] / gp, 'rpg': p['reb'] / gp, 'apg': p['ast'] / gp, 't3': p.get('fg3a', 0) >= 10}


def punteggi(arch, altezze=None):
    """Funzione pscore(p) da mettere in slots.pscore."""
    def pscore(p):
        q = righe_aggregate(p); q['h'] = q['h'] or (altezze or {}).get(p['id']) or 0
        return punteggio(p['id'], q, arch)
    return pscore


def prepara(players, arch, memoria):
    """Prima di assegnare i ruoli di una squadra: cerca il ruolo dichiarato di chi non è in tabella.
    memoria: file con quanto già trovato (o cercato a vuoto) durante questo aggiornamento."""
    M = json.load(open(memoria)) if os.path.exists(memoria) else {}
    for k, v in M.items():
        if v: T[arch].setdefault(k, v)
    nuovi = {str(p['id']): (p['n'], p.get('by') or '', stima(righe_aggregate(p), arch)) for p in players if str(p['id']) not in T[arch] and str(p['id']) not in M}
    if not nuovi: return
    cerca_nuovi(nuovi, arch)
    M.update({k: T[arch].get(k) for k in nuovi}); json.dump(M, open(memoria, 'w'))


def _curl(*a):
    r = subprocess.run(['curl', '-sL', '-m', '60', *a], capture_output=True, text=True)
    return r.stdout


def cerca_nuovi(giocatori, arch):
    """Per chi non è nella tabella (nuovi arrivi): ruolo da Wikidata e Wikipedia, per nome e anno di nascita.
    giocatori: {id: (nome, anno, stima)}. Senza risposta resta la stima statistica."""
    nuovi = {k: v for k, v in giocatori.items() if str(k) not in T[arch] and v[1]}
    nomi = sorted({v[0].replace('"', '') for v in nuovi.values()}); R = {}
    for i in range(0, len(nomi), 80):
        vals = ' '.join(json.dumps(n, ensure_ascii=False) + '@en' for n in nomi[i:i + 80])
        q = ('SELECT ?n ?b (GROUP_CONCAT(DISTINCT ?p;separator="|") AS ?pos) (SAMPLE(?e) AS ?en) WHERE { VALUES ?n {' + vals + '} ?x rdfs:label ?n; wdt:P106 wd:Q3665646; wdt:P569 ?b. '
             'OPTIONAL{?x wdt:P413 ?p} OPTIONAL{?e schema:about ?x; schema:isPartOf <https://en.wikipedia.org/>} } GROUP BY ?n ?b')
        t = _curl('-G', '-H', 'Accept: text/csv', '--data-urlencode', 'query=' + q, 'https://query.wikidata.org/sparql')
        if not t.startswith('n,'): print('ruoli: Wikidata non risponde, uso la stima', flush=True); continue
        for r in list(csv.reader(io.StringIO(t)))[1:]: R[r[0], r[1][:4]] = (r[2], r[3])
    n = 0
    for pid, (nome, anno, s) in nuovi.items():
        f = R.get((nome.replace('"', ''), str(anno)))
        if not f: continue
        v = None
        if f[1]:
            v = valore(ruoli_da_testo(_curl('https://en.wikipedia.org/w/index.php?title=' + f[1].rsplit('/wiki/', 1)[1] + '&action=raw'), 'en')); time.sleep(.3)
        if v is None:
            p = [WD[x.rsplit('/', 1)[1]] for x in f[0].split('|') if x.rsplit('/', 1)[-1] in WD]
            v = sum(p) / len(p) if p else None
        if v is not None: T[arch][str(pid)] = [v, round(s, 2)]; n += 1
    print(f'ruoli: {len(nuovi)} giocatori nuovi, {n} con ruolo dichiarato', flush=True)
