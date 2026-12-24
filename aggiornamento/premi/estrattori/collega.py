"""Collega le pagine di Wikipedia a Wikidata: serve a riconoscere la stessa opera in lingue diverse.

wikidata.json: 'lingua:pagina' -> [Q, tipi, nome inglese, nome italiano, altri nomi]
wikidata_c.json (cinema): in più l'anno di uscita e i registi, che completano gli albi dove mancano.
"""
import json, re, subprocess, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor

AGENTE = 'archivio-premi/1.0'
VUOTO = {False: ['', '', '', '', []], True: ['', '', '', '', [], 0, '']}
# «mul» è il nome valido per tutte le lingue: Wikidata lo usa al posto di quello inglese quando coincidono
COMUNE = '?a schema:about ?i. OPTIONAL{?i wdt:P31 ?t} OPTIONAL{?i rdfs:label ?en FILTER(LANG(?en)="en")} OPTIONAL{?i rdfs:label ?mu FILTER(LANG(?mu)="mul")} OPTIONAL{?i rdfs:label ?it FILTER(LANG(?it)="it")} '
CAMPI = '?a ?i (GROUP_CONCAT(DISTINCT ?t;separator=" ") AS ?ts) (SAMPLE(?en) AS ?e) (SAMPLE(?mu) AS ?u) (SAMPLE(?it) AS ?s) '
ITALIANO = '(SAMPLE(?iw) AS ?wi) '
DOMANDA = {
    False: ('SELECT ' + CAMPI + '(GROUP_CONCAT(DISTINCT ?x;separator="|") AS ?al) WHERE { VALUES ?a {%s} ' + COMUNE +
            'OPTIONAL{?i rdfs:label ?x FILTER(LANG(?x) IN ("fr","es","de","pt","nl","sv"))} } GROUP BY ?a ?i'),
    True: ('SELECT ' + CAMPI + ITALIANO + '(MIN(YEAR(?d)) AS ?y) (GROUP_CONCAT(DISTINCT ?rl;separator="|") AS ?rs) WHERE { VALUES ?a {%s} ' + COMUNE +
           # il titolo italiano di un film è più affidabile nella voce della Wikipedia italiana che nell'etichetta
           'OPTIONAL{?w schema:about ?i; schema:isPartOf <https://it.wikipedia.org/>; schema:name ?iw} OPTIONAL{?i wdt:P577 ?d} OPTIONAL{?i wdt:P57 ?r. OPTIONAL{?r rdfs:label ?r1 FILTER(LANG(?r1)="en")} OPTIONAL{?r rdfs:label ?r2 FILTER(LANG(?r2)="mul")} BIND(COALESCE(?r1,?r2) AS ?rl)} } GROUP BY ?a ?i'),
}


def _chiedi(argomenti):
    return subprocess.run(['curl', '-s', '-m', '60', '--retry', '3', '-A', AGENTE] + argomenti, capture_output=True, text=True).stdout


def _blocco(pagine, cinema):
    """Risposta di Wikidata per un gruppo di pagine, o None se non risponde."""
    # l'apostrofo negli indirizzi di Wikidata è %27
    v = ' '.join('<https://%s.wikipedia.org/wiki/%s>' % (x[:2], urllib.parse.quote(x[3:].replace(' ', '_'), safe='()!,;:@$*~/-_.')) for x in pagine)
    try:
        righe = json.loads(_chiedi(['-H', 'Accept: application/sparql-results+json', '--data-urlencode', 'query=' + DOMANDA[cinema] % v, 'https://query.wikidata.org/sparql']))['results']['bindings']
    except ValueError:
        return None
    out = {}
    for b in righe:
        g = lambda k: b.get(k, {}).get('value', '')
        lingua, pagina = re.match(r'https://(\w+)\.wikipedia\.org/wiki/(.+)', urllib.parse.unquote(g('a'))).groups()
        tipi = ' '.join(x.split('/')[-1] for x in g('ts').split())
        out[lingua + ':' + pagina.replace('_', ' ')] = [g('i').split('/')[-1], tipi, g('e') or g('u'), re.sub(r' \([^)]*\)$', '', g('wi')) or g('s'), *([[], int(g('y') or 0), g('rs')] if cinema else [g('al').split('|')])]
    return out


def _rinvii(pagine):
    """Pagine che rimandano a un'altra: quella vera. Un rinvio a un paragrafo non vale: è un'altra opera."""
    out = {}
    for lingua in sorted({x[:2] for x in pagine}):
        tt = [x[3:] for x in pagine if x[:2] == lingua]
        for i in range(0, len(tt), 50):
            for attesa in (5, 30, 0):
                try:
                    q = json.loads(_chiedi(['--data-urlencode', 'titles=' + '|'.join(tt[i:i + 50]), f'https://{lingua}.wikipedia.org/w/api.php?action=query&redirects=1&format=json']))['query']
                    break
                except ValueError:
                    time.sleep(attesa)
                    q = {}
            norma = {x['from']: x['to'] for x in q.get('normalized', [])}
            vera = {x['from']: x['to'] for x in q.get('redirects', []) if not x.get('tofragment')}
            for t in tt[i:i + 50]:
                if norma.get(t, t) in vera:
                    out[f'{lingua}:{t}'] = f'{lingua}:{vera[norma.get(t, t)]}'
            time.sleep(1)
    return out


def collega(pagine, W, cinema=False):
    """Aggiunge a W le pagine mancanti. Quelle senza risposta si riprovano al giro successivo."""
    def giro(manca):
        gruppi = [manca[i:i + 120] for i in range(0, len(manca), 120)]
        with ThreadPoolExecutor(3) as p:
            esiti = list(p.map(lambda g: _blocco(g, cinema), gruppi))
        if None in esiti:
            print('Wikidata non risponde del tutto: i collegamenti si completano al prossimo giro')
        return {x: r.get(x) for g, r in zip(gruppi, esiti) if r is not None for x in g}
    trovate = giro(sorted(set(pagine) - set(W)))
    rinvii = _rinvii(sorted(x for x, v in trovate.items() if not v))
    vere = giro(sorted(set(rinvii.values()) - set(W)))
    for x, v in trovate.items():
        y = rinvii.get(x)
        W[x] = v or vere.get(y) or W.get(y) or list(VUOTO[cinema])


def leggi(f):
    return json.load(open(f, encoding='utf-8'))


def scrivi(f, W):
    righe = (json.dumps(k, ensure_ascii=False) + ':' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in sorted(W.items()))
    open(f, 'w', encoding='utf-8').write('{\n' + ',\n'.join(righe) + '\n}\n')
