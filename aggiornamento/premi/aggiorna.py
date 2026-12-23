"""Aggiorna /premi/ con i vincitori usciti dopo l'ultima volta. Uso: python aggiornamento/premi/aggiorna.py

1. Riscarica le fonti e rifà girare gli estrattori con cui è nato l'archivio.
2. Confronta il risultato con premi/dati.js, premio per premio, e prende solo le novità credibili:
   gli anni già chiusi restano come sono, e un premio la cui pagina ha cambiato forma non viene toccato.
3. Riscrive premi/dati.js, i numeri nella home e rapporto.md con le novità e i casi da guardare.
"""
import collections, datetime, json, os, re, subprocess, sys, unicodedata, urllib.parse
from concurrent.futures import ThreadPoolExecutor

DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(DIR))
EST = os.path.join(DIR, 'estrattori')
sys.path[:0] = [EST, os.path.dirname(DIR)]
from comune import oggi
from scarica import CART, ANNO

DATI = os.path.join(ROOT, 'premi', 'dati.js')
AMBITI = 'bvfl'
GRUPPI = [['bg2.py'], ['vg.py', 'vg2.py'], ['fu1.py', 'fu2.py', 'fu3.py'], ['li1.py'], ['li2.py'], ['li3.py'], ['li4.py']]
USCITE = ['r_bg', 'r_vg2', 'r_fu1', 'r_fu2', 'r_fu3', 'r_li1', 'r_li2', 'r_li3', 'r_li4']
PROVVISORI = re.compile(r'\b(tba|tbd|to be (announced|determined)|da (assegnare|definire|annunciare)|in attesa|on hold|a ser def\w*|à venir|por anunciar|steht noch aus)\b|^\W*$', re.I)


def nudo(t):
    t = unicodedata.normalize('NFKD', (t or '').lower())
    return re.sub(r'\W+', '', ''.join(c for c in t if not unicodedata.combining(c)))


def leggi():
    t = open(DATI, encoding='utf-8').read()
    d = json.JSONDecoder().raw_decode(t, t.index('const DATI=') + len('const DATI='))[0]
    out = []
    for c, y, t, au, ed, n, o, *resto in d['R']:
        pi, cat, a, _, m = d['C'][c]
        z, l = (resto + [0, ''])[:2] if len(resto) < 2 else resto[:2]
        out.append(dict(p=d['P'][pi]['id'], y=y, c=cat, t=t, au=au, ed=ed, n=n, z=z, l=l or None, a=AMBITI[a], m=m))
    return d, out


def passi(gruppo):
    """Fa girare in fila gli estrattori di un gruppo e restituisce i guasti."""
    guasti = []
    for f in gruppo:
        r = subprocess.run([sys.executable, os.path.join(EST, 'passi.py'), f], cwd=CART, env=dict(os.environ, PYTHONHASHSEED='0'), capture_output=True, text=True)
        guasti += [q for q in r.stdout.splitlines() if q.startswith(('GUASTO', 'NON SCARICATA'))]
        if r.returncode:
            guasti.append(f'{f} interrotto: ' + ' '.join(r.stderr.strip().splitlines()[-1:]))
    return guasti


def estrai():
    """Vincitori letti oggi dalle fonti, con al massimo tre gruppi di estrattori insieme."""
    with ThreadPoolExecutor(3) as p:
        guasti = [g for x in p.map(passi, GRUPPI) for g in x]
    for u in USCITE:
        if not os.path.exists(f'{CART}{u}.json'):
            json.dump([], open(f'{CART}{u}.json', 'w'))
            guasti.append(f'{u}: nessun risultato')
    guasti += passi(['fix.py', 'libri.py'])
    return json.load(open(CART + 'tutto.json')) + json.load(open(CART + 'r_libri.json')), guasti


def unisci(vecchi, letti):
    """Archivio più novità. Restituisce righe, novità accettate, novità sospese, premi non confrontabili."""
    V, L = collections.defaultdict(list), collections.defaultdict(list)
    for r in vecchi:
        V[r['p']].append(r)
    for r in letti:
        r['c'] = r['c'] or 'Premio speciale'
        L[r['p']].append(r)
    righe, nuove, sospese, fermi = [], [], [], []
    for p, v in V.items():
        n = L.get(p, [])
        ch = lambda r: (r['y'], nudo(r['t']))
        nv, nn = {ch(r) for r in v}, {ch(r) for r in n}
        trovati = len(nv & nn) / len(nv)
        if trovati < .9:
            fermi.append((p, trovati))
            righe += v
            continue
        ultimo = max(r['y'] for r in v)
        recenti = [r for r in v if r['y'] >= ANNO - 15]
        tetto = collections.defaultdict(int)  # quanti vincitori ha avuto al massimo in un anno ogni categoria
        for (y, c), k in collections.Counter((r['y'], r['c']) for r in recenti or v).items():
            tetto[c] = max(tetto[c], k)
        solito = max(tetto.values())
        anni = {r['y'] for r in v}
        aggiunte = [r for r in n if ch(r) not in nv and (r['y'] >= ANNO - 1 or r['y'] not in anni)]
        per_cat = collections.Counter((r['y'], r['c']) for r in n if r['y'] >= ANNO - 1 or r['y'] not in anni)
        gia = {(r['y'], r['c']) for r in v}
        buone = []
        for r in aggiunte:
            perche = None
            if r['y'] > ANNO + 1 or r['y'] > ultimo + 3:
                perche = 'anno improbabile'
            elif PROVVISORI.search(r['t']) or len(r['t']) > 160:
                perche = 'testo provvisorio o strano'
            elif per_cat[r['y'], r['c']] > tetto.get(r['c'], solito) + 1:
                perche = 'troppi nomi per una categoria: forse sono candidati'
            elif (r['y'], r['c']) in gia and tetto[r['c']] < 2:
                perche = 'la categoria ha già un vincitore in quell’anno'
            if perche:
                sospese.append((r, perche))
            else:
                buone.append(r)
        nuove += buone
        righe += v + buone
    for p in set(L) - set(V):  # premio appena aggiunto alle schede
        nuove += L[p]
        righe += L[p]
    return righe, nuove, sospese, fermi


def wikidata(righe):
    """Aggiunge a wikidata.json le voci dei nuovi vincitori: servono a riconoscere la stessa opera in più lingue."""
    f = os.path.join(DIR, 'wikidata.json')
    W = json.load(open(f, encoding='utf-8'))
    manca = sorted({r['l'] for r in righe if r['l'] and not r['z']} - set(W))
    for i in range(0, len(manca), 100):
        v = ' '.join('<https://%s.wikipedia.org/wiki/%s>' % (x[:2], urllib.parse.quote(x[3:].replace(' ', '_'), safe="()!,;:@$*~'/-_.")) for x in manca[i:i + 100])
        q = ('SELECT ?a ?i (GROUP_CONCAT(DISTINCT ?t;separator=" ") AS ?ts) (SAMPLE(?en) AS ?e) (SAMPLE(?it) AS ?s) (GROUP_CONCAT(DISTINCT ?x;separator="|") AS ?al) '
             'WHERE { VALUES ?a {%s} ?a schema:about ?i. OPTIONAL{?i wdt:P31 ?t} OPTIONAL{?i rdfs:label ?en FILTER(LANG(?en)="en")} OPTIONAL{?i rdfs:label ?it FILTER(LANG(?it)="it")} '
             'OPTIONAL{?i rdfs:label ?x FILTER(LANG(?x) IN ("fr","es","de","pt","nl","sv"))} } GROUP BY ?a ?i') % v
        r = subprocess.run(['curl', '-s', '-m', '60', '--retry', '3', '-A', 'archivio-premi/1.0', '-H', 'Accept: application/sparql-results+json',
                            '--data-urlencode', 'query=' + q, 'https://query.wikidata.org/sparql'], capture_output=True, text=True).stdout
        try:
            B = json.loads(r)['results']['bindings']
        except ValueError:
            print('Wikidata non risponde: i collegamenti si completano al prossimo giro')
            break
        g = lambda b, k: b.get(k, {}).get('value', '')
        for b in B:
            m = re.match(r'https://(\w+)\.wikipedia\.org/wiki/(.+)', urllib.parse.unquote(g(b, 'a')))
            W[m[1] + ':' + m[2].replace('_', ' ')] = [g(b, 'i').split('/')[-1], ' '.join(x.split('/')[-1] for x in g(b, 'ts').split()), g(b, 'e'), g(b, 's'), g(b, 'al').split('|')]
        for x in manca[i:i + 100]:
            W.setdefault(x, ['', '', '', '', []])
    open(f, 'w', encoding='utf-8').write('{\n' + ',\n'.join(json.dumps(k, ensure_ascii=False) + ':' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in sorted(W.items())) + '\n}\n')


def pubblica(d, righe):
    json.dump(righe, open(CART + 'uniti.json', 'w'), ensure_ascii=False)
    json.dump({p['id']: p['ling'] for p in d['P']}, open(CART + 'lingue.json', 'w'))
    r = subprocess.run([sys.executable, os.path.join(EST, 'finale.py'), CART + 'dati.js'], cwd=CART, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('finale.py: ' + r.stderr[-800:])
    print(r.stdout.strip()[-200:])
    os.replace(CART + 'dati.js', DATI) if os.stat(CART).st_dev == os.stat(ROOT).st_dev else open(DATI, 'w').write(open(CART + 'dati.js').read())
    # numeri nella scheda della home
    home = os.path.join(ROOT, 'index.html')
    s = open(home, encoding='utf-8').read()
    k = re.search(r"\{href:'premi/'.*", s)
    quanti = len({r['p'] for r in righe})
    riga = re.sub(r"note:'\d+ premi · [\d.]+ vincitori'", f"note:'{quanti} premi · {len(righe):,} vincitori'".replace(',', '.'), k[0])
    riga = re.sub(r"desc:'\d+ premi", f"desc:'{quanti} premi", riga)
    riga = re.sub(r"Dati al \d+ \w+ \d{4}", 'Dati al ' + oggi(), riga)
    open(home, 'w', encoding='utf-8').write(s[:k.start()] + riga + s[k.end():])


def rapporto(d, nuove, sospese, fermi, guasti, tot):
    N = {p['id']: p['n'] for p in leggi()[0]['P']}
    v = lambda r: f"- {N[r['p']]} {r['y']}, {r['c']}: **{r['t']}**" + (f" di {r['au']}" if r['au'] else '')
    s = [f'# Premi, aggiornamento del {oggi()}', '', f'{tot} vincitori in archivio, {len(nuove)} nuovi.', '']
    if nuove:
        s += ['## Nuovi', ''] + [v(r) for r in sorted(nuove, key=lambda r: (N[r['p']], -r['y']))] + ['']
    if sospese:
        s += ['## Da guardare: non aggiunti', ''] + [v(r) + f' ({k})' for r, k in sospese] + ['']
    if fermi:
        s += ['## Premi non confrontabili', '', 'La fonte non risponde o la pagina ha cambiato forma: l’albo resta quello già pubblicato.', '']
        s += [f'- {N[p]}: ritrovato il {q:.0%} dei vincitori già in archivio' for p, q in sorted(fermi, key=lambda x: x[1])] + ['']
    if guasti:
        s += ['## Guasti degli estrattori', ''] + [f'- `{g}`' for g in guasti] + ['']
    testo = '\n'.join(s)
    open(os.path.join(DIR, 'rapporto.md'), 'w', encoding='utf-8').write(testo)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        open(os.environ['GITHUB_STEP_SUMMARY'], 'a').write(testo)
    print(testo[:3000])


def main():
    d, vecchi = leggi()
    letti, guasti = estrai()
    righe, nuove, sospese, fermi = unisci(vecchi, letti)
    if len(fermi) > len(d['P']) / 4:
        rapporto(d, [], sospese, fermi, guasti, len(vecchi))
        raise SystemExit(f'{len(fermi)} premi su {len(d["P"])} non confrontabili: non pubblico nulla')
    wikidata(righe)
    pubblica(d, righe)
    rapporto(d, nuove, sospese, fermi, guasti, len(righe))


if __name__ == '__main__':
    main()
