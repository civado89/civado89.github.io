"""Aggiorna la Champions League in corso in champions-archivio/index.html e nelle carriere (carriere/NN.js).

Fonti: API UEFA (match.uefa.com) per gare, distinte ed eventi; Wikidata per collegare l'id UEFA
alla voce Wikipedia e per l'altezza; Wikipedia (en, poi it) per carriere e lato preferito.
Le stagioni chiuse restano quelle già nella pagina; le carriere vengono riscritte solo per i
giocatori della stagione in corso (gli altri restano come sono).
"""
import sys, os, re, json, csv, io, time, glob, datetime, subprocess, difflib, unicodedata, urllib.parse
import concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from comune import Pagina, ROOT, J, dl, oggi, sostituisci_stagione

H = dl('ucl'); R = dl('ucl', 'raw'); WD = dl('ucl', 'wd')
NCH = 48
CARDIR = os.path.join(ROOT, 'champions-archivio', 'carriere')
LINE = {'P': 'GOALKEEPER', 'D': 'DEFENDER', 'C': 'MIDFIELDER', 'A': 'FORWARD'}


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


def sparql(q):
    for k in range(5):
        r = subprocess.run(['curl', '-s', '-m', '120', '-G', 'https://query.wikidata.org/sparql', '--data-urlencode', 'query=' + q, '-H', 'Accept: text/csv'], capture_output=True, text=True)
        if r.stdout.startswith('p,'): return list(csv.reader(io.StringIO(r.stdout)))[1:]
        time.sleep(10 * (k + 1))
    print('Wikidata non risponde', flush=True)
    return []


def wikidata(ids):
    """id UEFA -> {'q','en','it','h'} da Wikidata (P2276 = UEFA player ID, P2048 = altezza)."""
    out = {}
    ids = sorted(ids)
    for i in range(0, len(ids), 150):
        vals = ' '.join(f'"{u}"' for u in ids[i:i + 150])
        q = f'''SELECT ?p ?u ?en ?it ?h WHERE {{ VALUES ?u {{ {vals} }} ?p wdt:P2276 ?u.
          OPTIONAL{{?en schema:about ?p; schema:isPartOf <https://en.wikipedia.org/>}}
          OPTIONAL{{?it schema:about ?p; schema:isPartOf <https://it.wikipedia.org/>}}
          OPTIONAL{{?p wdt:P2048 ?h}} }}'''
        for row in sparql(q):
            p, u, en, it, h = (row + [''] * 5)[:5]
            d = out.setdefault(u, {'q': p.rsplit('/', 1)[-1]})
            if en: d['en'] = urllib.parse.unquote(en.rsplit('/wiki/', 1)[1])
            if it: d['it'] = urllib.parse.unquote(it.rsplit('/wiki/', 1)[1])
            if h:
                try:
                    v = float(h); cm = round(v * 100) if v < 3 else round(v)
                    if 150 <= cm <= 210: d['h'] = cm
                except ValueError: pass
        time.sleep(1)
    return out


def main():
    pg = Pagina('champions-archivio')
    D = pg.get('let DATA='); CLUB = pg.get('const CLUB=')
    t = datetime.date.today(); e0 = t.year + 1 if t.month >= 7 else t.year
    ends = sorted({int(s['c'][1:]) for s in D if s.get('live')} | {e0})
    print('Champions: stagioni da aggiornare', ends, flush=True)

    # 1. gare, distinte ed eventi dall'API UEFA (seasonYear = anno di fine dal 2007-08)
    import fetch
    done = []
    for end in ends:
        for f in glob.glob(f'{R}/s{end}_*.json'): os.remove(f)  # l'elenco gare cambia a ogni turno
        ms = fetch.season(end)
        main_ = [m for m in ms if m.get('competitionPhase') == 'TOURNAMENT' and m.get('status') == 'FINISHED']
        os.makedirs(f'{R}/m', exist_ok=True)
        for m in main_:
            fetch.get(f"{fetch.B}matches/{m['id']}/lineups", f"{R}/m/{m['id']}_l.json")
            fetch.get(f"{fetch.B}matches/{m['id']}/events?filter=LINEUP&offset=0&limit=500&order=ASC", f"{R}/m/{m['id']}_e.json")
        print(end, len(ms), 'gare in calendario,', len(main_), 'giocate', flush=True)
        if main_: done.append((end, main_))
    if not done: return

    # 2. giocatori della stagione
    ids = set()
    for end, ms in done:
        for m in ms:
            try: l = json.load(open(f"{R}/m/{m['id']}_l.json"))
            except Exception: continue
            for s in ('homeTeam', 'awayTeam'):
                for q in (l.get(s) or {}).get('field', []) + (l.get(s) or {}).get('bench', []): ids.add(q['player']['id'])
    print(len(ids), 'giocatori', flush=True)

    # 3. ruolo noto (dalle stagioni già nella pagina) e altezze
    GP, HT = {}, {}
    for s in D:
        for tm in s['t']:
            for p in tm['p']:
                if p[2] in LINE: GP[p[0]] = LINE[p[2]]
                if p[3]: HT[p[0]] = p[3]
    json.dump(GP, open(H + '/gpos.json', 'w'))

    # 4. voce Wikipedia: Wikidata, altrimenti la fonte già usata per la carriera
    B = load_chunks()
    WDX = wikidata(ids)
    for u in ids:
        if u in WDX and (WDX[u].get('en') or WDX[u].get('it')): continue
        old = B[chunk(u)].get(u)
        if old and old.get('s'):
            lang, title = old['s'].split(':', 1)
            WDX.setdefault(u, {'q': ''})[lang] = title
    for u, v in WDX.items():
        if v.get('h') and u not in HT: HT[u] = v['h']
    json.dump({u: {k: v[k] for k in ('q', 'en', 'it') if k in v} for u, v in WDX.items()}, open(WD + '/extra.json', 'w'), ensure_ascii=False)
    print(sum(1 for u in ids if WDX.get(u, {}).get('en') or WDX.get(u, {}).get('it')), 'giocatori con voce Wikipedia', flush=True)

    # 5. carriere e lato preferito da Wikipedia
    import careers
    WP = {}
    def one(u):
        info = WDX.get(u)
        if not info or not (info.get('en') or info.get('it')): return u, None
        return u, careers.career(info)
    CR = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for u, c in ex.map(one, sorted(ids)): CR[u] = c
    for u in ids:
        info = WDX.get(u) or {}
        if info.get('en'):
            txt = careers.raw('en', info['en'])
            m = re.search(r'\|\s*position\s*=\s*(.*?)\n\s*\|', txt or '', re.S)
            if m:
                s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', m.group(1)); s = re.sub(r'<.*?>|\{\{(flatlist|hlist|plainlist|ubl)\|?|\}\}|\{\{.*?\}\}', '', s, flags=re.I | re.S)
                WP[u] = ' '.join(s.replace('*', ' ').split())[:80]; continue
        if info.get('it'):
            txt = careers.raw('it', info['it'])
            m = re.search(r'\|\s*Ruolo\s*=\s*([^\n]*)', txt or '')
            if m:
                sl = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', m.group(1)).lower()
                WP[u] = sl.replace('destro', 'right').replace('sinistro', 'left').replace('destra', 'right').replace('sinistra', 'left')[:80]
    json.dump(WP, open(H + '/wikipos.json', 'w'), ensure_ascii=False)

    def infobox(lang, title):
        tx = careers.raw(lang, title) if title else ''
        if not tx: return None
        rows = []
        for k in range(1, 40):
            y = re.search(rf'\|\s*years{k}\s*=\s*([^\n|]*)', tx); c = re.search(rf'\|\s*clubs{k}\s*=\s*([^\n]*)', tx)
            if not y or not c: continue
            cap = re.search(rf'\|\s*caps{k}\s*=\s*([^\n|]*)', tx); gl = re.search(rf'\|\s*goals{k}\s*=\s*([^\n|]*)', tx)
            cl = careers.clean(re.split(r'\|\s*(?:caps|goals|years|clubs)\d*\s*=', c.group(1))[0]).replace('→', '').strip()
            rows.append([careers.clean(y.group(1)), cl, '', careers.num(careers.clean(cap.group(1))) if cap else None, careers.num(careers.clean(gl.group(1))) if gl else None])
        nat = []
        for k in range(1, 15):
            y = re.search(rf'\|\s*nationalyears{k}\s*=\s*([^\n|]*)', tx); c = re.search(rf'\|\s*nationalteam{k}\s*=\s*([^\n]*)', tx)
            if not y or not c: continue
            cap = re.search(rf'\|\s*nationalcaps{k}\s*=\s*([^\n|]*)', tx); gl = re.search(rf'\|\s*nationalgoals{k}\s*=\s*([^\n|]*)', tx)
            nat.append([careers.clean(re.split(r'\|\s*national(?:caps|goals|years|team)\d*\s*=', c.group(1))[0]), careers.clean(y.group(1)), careers.num(careers.clean(cap.group(1))) if cap else 0, careers.num(careers.clean(gl.group(1))) if gl else 0])
        return rows, nat

    def car_of(pid):
        """Stesso formato di build.py: {'s','r','n'} oppure da infobox con 'i':1."""
        d = CR.get(pid); info = WDX.get(pid) or {}
        if d and d.get('club'):
            r = [[x['s'], x['c'], x.get('d', ''), x.get('La'), x.get('Lg'), x.get('Na'), x.get('Ng'), x.get('Ea'), x.get('Eg'), x.get('Oa'), x.get('Og'), x.get('Ta'), x.get('Tg')] for x in d['club']]
            for x in r:
                if x[11] is None and any(v is not None for v in x[3:11]): x[11] = sum(v or 0 for v in x[3:11:2]); x[12] = sum(v or 0 for v in x[4:11:2])
            n = [[x['t'], x['y'], x['a'], x['g']] for x in (d.get('nat') or [])]
            if not n and d['src'].startswith('it:') and info.get('en'):
                ib = infobox('en', info['en'])
                if ib: n = [[a, b, c or 0, e or 0] for a, b, c, e in ib[1]]
            return {'s': d['src'], 'r': r, 'n': n}
        if info.get('en'):
            ib = infobox('en', info['en'])
            if ib and ib[0]: return {'s': 'en:' + info['en'], 'r': ib[0], 'n': [[a, b, c or 0, e or 0] for a, b, c, e in ib[1]], 'i': 1}
        return B[chunk(pid)].get(pid)  # niente di nuovo: resta la carriera già pubblicata

    CAR = {u: car_of(u) for u in ids}

    # 6. aggregazione della stagione (stesso codice dell'archivio)
    import agg

    def nrm(s): return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()).split())
    STOP = {'fc', 'cf', 'ac', 'as', 'sc', 'fk', 'sk', 'club', 'de', 'real', 'sporting', 'afc', 'ss', 'calcio', 'football', 'sv', 'bv', 'tsv', 'vfb', 'vfl', 'rc', 'cd', 'ud', 'sd', 'ca', 'cs', 'ssc', 'olympique', 'united', 'city', 'the', 'f', 'c', '1', '04', '09', '05'}
    def same_club(a, b):
        a, b = nrm(a), nrm(b)
        if not a or not b: return False
        if a == b or a in b or b in a: return True
        if (set(a.split()) - STOP) & (set(b.split()) - STOP): return True
        return difflib.SequenceMatcher(None, a, b).ratio() > 0.75

    for end, _ in done:
        s, cl = agg.build(end)
        for k, v in cl.items(): CLUB[k] = v
        lab = s['l']
        for tm in s['t']:
            dates = tm.pop('_dates'); fl = tm.pop('fl')
            first, last = min(dates), max(dates)
            A = []; Dp = []
            for p in tm['p']:
                p[3] = HT.get(p[0])
                if not p[14]: continue
                c = CAR.get(p[0])
                rows = [r for r in (c or {}).get('r', []) if r[0] == lab] if c and not c.get('i') else []
                clubs = []
                for r in rows:
                    if not clubs or not same_club(clubs[-1], r[1]): clubs.append(r[1])
                if len(clubs) < 2: continue
                me = [k for k, cn in enumerate(clubs) if same_club(cn, tm['n']) or same_club(cn, cl[tm['c']]['n'])]
                if len(me) != 1: continue
                k = me[0]; f0, l0 = fl[p[0]]
                if k > 0 and f0 > first: A.append([p[0], p[1], f0, clubs[k - 1].replace('(loan)', '(prestito)')])
                if k < len(clubs) - 1 and l0 < last: Dp.append([p[0], p[1], l0, clubs[k + 1].replace('(loan)', '(prestito)')])
            tm['mv']['a'] = sorted(A, key=lambda x: x[2]); tm['mv']['d'] = sorted(Dp, key=lambda x: x[2])
        s['mvnote'] = "Giocatori: arrivati o partiti a Champions in corso se la loro carriera su Wikipedia mostra due squadre nella stessa stagione e se hanno saltato almeno una gara di Champions della squadra prima di arrivare o dopo essere partiti; la data è quella della prima o dell'ultima convocazione in Champions, non quella del trasferimento. Allenatori: dalle distinte ufficiali di ogni gara."
        print(s['c'], sostituisci_stagione(D, s), len(s['t']), 'squadre', 'in corso' if s['live'] else 'chiusa', flush=True)

    # 7. carriere: riscrive solo i blocchi che contengono giocatori cambiati
    changed = set()
    for u, c in CAR.items():
        if c and B[chunk(u)].get(u) != c: B[chunk(u)][u] = c; changed.add(chunk(u))
    for k in sorted(changed):
        open(f'{CARDIR}/{k:02d}.js', 'w', encoding='utf-8').write('Object.assign(window.CAR,' + J(B[k]) + ');\n')
    print('blocchi carriere riscritti:', len(changed), flush=True)
    pg.set('let DATA=', D); pg.set('const CLUB=', CLUB); pg.set('const GEN=', oggi()); pg.save()


if __name__ == '__main__':
    main()
