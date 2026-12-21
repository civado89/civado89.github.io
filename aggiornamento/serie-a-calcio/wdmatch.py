"""Abbina i giocatori ESPN a Wikidata: prima con l'ID ESPN FC (P3681), poi con data di nascita + cognome.
Scrive ~/dl/sa/wd.json = {id ESPN: {'q','en','it','h'}} (h = altezza in cm da Wikidata)."""
import json, os, glob, re, csv, io, time, subprocess, unicodedata, urllib.parse, collections, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from comune import dl
H = dl('sa'); A = H + '/raw/ath'
OUT = H + '/wd.json'


def sparql(q):
    for k in range(5):
        r = subprocess.run(['curl', '-s', '-m', '120', '-G', 'https://query.wikidata.org/sparql', '--data-urlencode', 'query=' + q,
                            '-H', 'Accept: text/csv', '-A', 'archivio-serie-a/1.0 (sito personale)'], capture_output=True, text=True)
        if r.stdout[:2] in ('p,', 'u,', 'd,'): return list(csv.reader(io.StringIO(r.stdout)))[1:]
        time.sleep(10 * (k + 1))
    print('Wikidata non risponde', flush=True)
    return []


def nrm(s):
    return re.sub(r'[^a-z ]', '', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()).split()


def dob(a):
    m = re.match(r'(\d+)/(\d+)/(\d{4})', a.get('displayDOB') or '')
    return f'{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}' if m else None


def sitelinks(row, d):
    if len(row) > 2 and row[2]: d['en'] = urllib.parse.unquote(row[2].rsplit('/wiki/', 1)[1])
    if len(row) > 3 and row[3]: d['it'] = urllib.parse.unquote(row[3].rsplit('/wiki/', 1)[1])
    if len(row) > 4 and row[4]:
        try:
            v = float(row[4]); cm = round(v * 100) if v < 3 else round(v)
            if 150 <= cm <= 210: d['h'] = cm
        except ValueError: pass


SL = '''OPTIONAL{?en schema:about ?p; schema:isPartOf <https://en.wikipedia.org/>}
  OPTIONAL{?it schema:about ?p; schema:isPartOf <https://it.wikipedia.org/>} OPTIONAL{?p wdt:P2048 ?h}'''


def run(ids=None):
    ath = {}
    for f in glob.glob(A + '/*.json'):
        a = json.load(open(f)); ath[a['id']] = a
    ids = sorted(ids or ath)
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}
    todo = [u for u in ids if u not in out]
    # 1. ID ESPN FC
    for i in range(0, len(todo), 200):
        vals = ' '.join(f'"{u}"' for u in todo[i:i + 200])
        for row in sparql(f'SELECT ?u ?p ?en ?it ?h WHERE {{ VALUES ?u {{ {vals} }} ?p wdt:P3681 ?u. {SL} }}'):
            u = row[0]; d = out.setdefault(u, {'q': row[1].rsplit('/', 1)[-1], 'via': 'id'})
            sitelinks(row[1:] and [row[1], row[1]] + row[2:], d) if False else sitelinks([row[1], row[1], row[2], row[3], row[4] if len(row) > 4 else ''], d)
    print('con ID ESPN su Wikidata:', sum(1 for u in todo if u in out), flush=True)
    # 2. data di nascita + cognome (calciatori): query leggere in parallelo, poi voci e altezza per i soli abbinati
    rest = [u for u in todo if u not in out and u in ath and dob(ath[u])]
    bydate = collections.defaultdict(list)
    for u in rest: bydate[dob(ath[u])].append(u)
    dates = sorted(bydate)
    def batch(ch):
        vals = ' '.join(f'"{d}T00:00:00Z"^^xsd:dateTime' for d in ch)
        return ch, sparql(f'''SELECT ?d ?p ?lab WHERE {{ VALUES ?d {{ {vals} }} ?p wdt:P569 ?d; wdt:P106 wd:Q937857.
          OPTIONAL{{?p rdfs:label ?lab FILTER(lang(?lab)="en")}} }}''')
    import concurrent.futures as cf
    found = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for k, (ch, rows) in enumerate(ex.map(batch, [dates[i:i + 60] for i in range(0, len(dates), 60)])):
            if not rows: continue   # Wikidata non ha risposto: riproverà al prossimo giro
            cand = collections.defaultdict(list)
            for row in rows:
                row = row + [''] * 3
                cand[row[0][:10]].append(row)
            for d in ch:
                for u in bydate[d]:
                    a = ath[u]
                    toks = set(nrm(a.get('displayName')) + nrm(a.get('firstName')) + nrm(a.get('lastName')))
                    last = nrm(a.get('lastName'))[-1:] or nrm(a.get('displayName'))[-1:]
                    best = set()
                    for row in cand.get(d, []):
                        lt = set(nrm(row[2]))
                        if (last and last[0] in lt) or (toks and len(toks & lt) >= 1 and len(lt) <= 1) or (len(toks & lt) >= 2): best.add(row[1])
                    if len(best) == 1: found[u] = next(iter(best)).rsplit('/', 1)[-1]
                    else: out[u] = None
            if k % 10 == 0: print('date', k * 60, '/', len(dates), len(found), flush=True)
    qs = sorted(set(found.values())); info = {}
    for i in range(0, len(qs), 200):
        vals = ' '.join('wd:' + q for q in qs[i:i + 200])
        for row in sparql(f'SELECT ?p ?p2 ?en ?it ?h WHERE {{ VALUES ?p {{ {vals} }} BIND(?p AS ?p2) {SL} }}'):
            d = info.setdefault(row[0].rsplit('/', 1)[-1], {})
            sitelinks([row[0], row[0], row[2], row[3], row[4] if len(row) > 4 else ''], d)
    for u, q in found.items(): out[u] = {'q': q, 'via': 'nascita'} | info.get(q, {})
    json.dump(out, open(OUT, 'w'), ensure_ascii=False)
    print('abbinati', sum(1 for v in out.values() if v), 'su', len(out), '; con voce', sum(1 for v in out.values() if v and (v.get('en') or v.get('it'))))
    return out


if __name__ == '__main__':
    run()
