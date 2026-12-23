"""Completa le stagioni aggregate (agg/s{y}.json): nazionalità, anno di nascita, altezza, allenatori per giornata,
movimenti a stagione in corso; costruisce le carriere a blocchi. Scrive ~/dl/sa/final.json = {'D','CLUB','CAR'}."""
import sys, os, json, re, glob, difflib, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from comune import dl
import coaches, careers
H = dl('sa')
NATFIX = {'ROM': 'ROU', 'SBA': 'SRB', 'SER': 'SRB', 'SCG': 'SRB', 'GER': 'GER', 'HOL': 'NED', 'CZR': 'CZE', 'SVK': 'SVK', 'SVN': 'SVN', 'BOS': 'BIH', 'MAC': 'MKD', 'COT': 'CIV', 'IRE': 'IRL'}


def ld(f, d=None):
    try: return json.load(open(f))
    except Exception: return d


TMP_ = None


def ath(pid):
    global TMP_
    if str(pid).startswith('tm'):
        if TMP_ is None: TMP_ = ld(H + '/tm_players.json', {})
        v = TMP_.get(pid[2:]) or {}
        return v.get('nat') or '', v.get('by') or '', v.get('h')
    a = ld(f'{H}/raw/ath/{pid}.json') or {}
    nat = (a.get('citizenshipCountry') or {}).get('abbreviation') or ''
    nat = NATFIX.get(nat, nat)
    m = re.match(r'\d+/\d+/(\d{4})', a.get('displayDOB') or '')
    h = None
    m2 = re.match(r"(\d+)' (\d+)", a.get('displayHeight') or '')
    if m2:
        h = round((int(m2.group(1)) * 12 + int(m2.group(2))) * 2.54)
        if not 150 <= h <= 210: h = None
    return nat, (m.group(1) if m else ''), h


def nrm(s): return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()).split())
STOP = {'fc', 'cf', 'ac', 'as', 'sc', 'fk', 'sk', 'club', 'de', 'real', 'sporting', 'afc', 'ss', 'calcio', 'football', 'sv', 'us', 'ssc', 'united', 'city', 'the', 'f', 'c', '1', 'hellas', 'internazionale'}


def same_club(a, b):
    a, b = nrm(a), nrm(b)
    if not a or not b: return False
    if a == b or a in b or b in a: return True
    if (set(a.split()) - STOP) & (set(b.split()) - STOP): return True
    return difflib.SequenceMatcher(None, a, b).ratio() > 0.75


def car_row(d):
    r = [[x['s'], x['c'], x.get('d', ''), x.get('La'), x.get('Lg'), x.get('Na'), x.get('Ng'), x.get('Ea'), x.get('Eg'), x.get('Oa'), x.get('Og'), x.get('Ta'), x.get('Tg')] for x in d['club']]
    for x in r:
        if x[11] is None and any(v is not None for v in x[3:11]): x[11] = sum(v or 0 for v in x[3:11:2]); x[12] = sum(v or 0 for v in x[4:11:2])
    return {'s': d['src'], 'r': r, 'n': [[x['t'], x['y'], x['a'], x['g']] for x in (d.get('nat') or [])]}


def penalties(y):
    """Righe «X ha scontato N punti di penalizzazione…» sotto la classifica della voce it.wikipedia della stagione."""
    t = careers.raw('it', f'Serie_A_{y}-{y + 1}') or ''
    t = re.sub(r'<ref[^>]*/>|<ref.*?</ref>', '', t, flags=re.S)
    out = []
    for m in re.finditer(r'^:+\s*(.*penalizza.*)$', t, re.M):
        x = coaches.link_text(re.sub(r"'''?", '', re.sub(r'\{\{Calcio ([^|}]+)[^}]*\}\}', r'\1', m.group(1))))
        if x and x not in out: out.append(x.rstrip('.') + '.')
    return out


def finish(s, cl, WD, CAR, y):
    """Completa una stagione aggregata: codice, nazionalità/nascita/altezza, allenatori, movimenti. CAR = {id: carriera|None} (riempito qui)."""
    end = y + 1; s['c'] = f'C{end}'; lab = s['l']
    wc = coaches.season_coaches(y)
    for tm in s['t']:
        dates = tm.pop('_dates'); fl = tm.pop('fl')
        # allenatori: giornata k = k-esima gara della squadra in ordine di data
        row = coaches.match_team(wc, tm['n'])
        co = []
        if row:
            for k, d in enumerate(sorted(dates)):
                nm = next((c[0] for c in wc[row] if c[1] <= k + 1 <= c[2]), None)
                if not nm: continue
                if not co or co[-1][0] != nm: co.append([nm, d, d])
                else: co[-1][2] = d
        else: print('allenatori non trovati:', y, tm['n'], flush=True)
        tm['co'] = [x[0] for x in co]
        tm['mv']['c'] = [[x[0], x[1] if k else None, x[2] if k < len(co) - 1 else None] for k, x in enumerate(co)]
        first, last = min(dates), max(dates)
        Ar, Dp = [], []
        for p in tm['p']:
            if p[0] in STESSO: fl[STESSO[p[0]]] = fl[p[0]]; p[0] = STESSO[p[0]]
            nat, by, h = ath(p[0])
            w = WD.get(p[0]) or {}
            p[3] = w.get('h') or h; p[4] = nat; p[5] = by
            fx = FIX.get(f"{lab}|{tm['n']}|{p[0]}") or FIX.get(p[0])
            if fx and fx.get('it') and fx['why'].startswith('segnaposto,'):
                fl['it:' + fx['it']] = fl[p[0]]; p[0] = 'it:' + fx['it']   # id proprio per scheda e carriera
            if fx:   # scheda ESPN riassegnata a un altro giocatore (checknames.py)
                p[1] = fx['n']; p[3] = None; p[4], p[5] = bio(fx.get('it'))
                if p[0] not in CAR:
                    c = careers.career({'it': fx['it']}) if fx.get('it') else None
                    CAR[p[0]] = car_row(c) if c and c.get('club') else None
            p[1] = GRAFIA.get(p[0], p[1])
            if p[0] not in CAR:
                c = ld(f'{H}/car/{p[0]}.json')
                CAR[p[0]] = car_row(c) if c and c.get('club') else None
            c = CAR[p[0]]
            if not p[14] or not c: continue
            rows = [r for r in c['r'] if r[0] == lab]
            clubs = []
            for r in rows:
                if not clubs or not same_club(clubs[-1], r[1]): clubs.append(r[1])
            if len(clubs) < 2: continue
            me = [k for k, cn in enumerate(clubs) if same_club(cn, tm['n'])]
            if len(me) != 1: continue
            k = me[0]; f0, l0 = fl[p[0]]
            if k > 0 and f0 > first: Ar.append([p[0], p[1], f0, clubs[k - 1].replace('(loan)', '(prestito)')])
            if k < len(clubs) - 1 and l0 < last: Dp.append([p[0], p[1], l0, clubs[k + 1].replace('(loan)', '(prestito)')])
        tm['mv']['a'] = sorted(Ar, key=lambda x: x[2]); tm['mv']['d'] = sorted(Dp, key=lambda x: x[2])
    s['mvnote'] = MVNOTE
    pen = penalties(y)
    if pen: s['res']['pen'] = pen
    return s


FIX = ld(os.path.join(HERE, 'nomi_corretti.json'), {})
STESSO = ld(os.path.join(HERE, 'stessa_persona.json'), {})   # stessa persona con due id in stagioni diverse: {id: id da tenere}
GRAFIA = ld(os.path.join(HERE, 'nomi_grafia.json'), {})   # nomi scritti male da ESPN: {id: nome}
NAZ = {'italiano': 'ITA', 'argentino': 'ARG', 'brasiliano': 'BRA', 'francese': 'FRA', 'spagnolo': 'ESP', 'ghanese': 'GHA', 'croato': 'CRO',
       'turco': 'TUR', 'uruguaiano': 'URU', 'paraguaiano': 'PAR', 'senegalese': 'SEN', 'ivoriano': 'CIV', 'maliano': 'MLI', 'portoghese': 'POR',
       'colombiano': 'COL', 'serbo': 'SRB', 'sloveno': 'SVN', 'ucraino': 'UKR', 'russo': 'RUS', 'svizzero': 'SUI', 'tedesco': 'GER', 'olandese': 'NED',
       'belga': 'BEL', 'nigeriano': 'NGA', 'camerunese': 'CMR', 'cileno': 'CHI', 'greco': 'GRE', 'albanese': 'ALB', 'rumeno': 'ROU', 'romeno': 'ROU'}


def bio(title):
    """Nazionalità e anno di nascita dal template Bio della voce it.wikipedia."""
    t = careers.raw('it', title) if title else ''
    y = re.search(r'\|\s*AnnoNascita\s*=\s*(\d{4})', t or ''); n = re.search(r'\|\s*Nazionalità\s*=\s*([a-zà-ù]+)', t or '')
    return (NAZ.get(n.group(1), '') if n else ''), (y.group(1) if y else '')


MVNOTE = "Giocatori: arrivati o partiti a stagione in corso se la loro carriera su Wikipedia mostra due squadre nella stessa stagione e se hanno saltato almeno una gara di campionato della squadra prima di arrivare o dopo essere partiti; la data è quella della prima o dell'ultima convocazione, non quella del trasferimento. Allenatori: tabella degli allenatori per giornata della voce «Serie A» di it.wikipedia."


def main(years):
    WD = ld(H + '/wd.json', {})
    D = []; CLUB = {}; CAR = {}
    for y in years:
        A = ld(f'{H}/agg/s{y}.json')
        if not A: continue
        CLUB.update(A['cl'])
        D.append(finish(A['s'], A['cl'], WD, CAR, y))
        print(D[-1]['c'], len(D[-1]['t']), flush=True)
    D.sort(key=lambda s: s['c'])
    CAR = {k: v for k, v in CAR.items() if v}
    json.dump({'D': D, 'CLUB': CLUB, 'CAR': CAR}, open(H + '/final.json', 'w'), ensure_ascii=False)


if __name__ == '__main__':
    main([int(a) for a in sys.argv[1:]] or list(range(1995, 2027)))


# ---------------------------------------------------------------- ruolo da Wikipedia (lato preferito e reparto per chi non ne ha uno ESPN)
def wikipos(ids, WD):
    WP = {}
    for u in ids:
        info = WD.get(u) or {}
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
    return WP


KW = [('goalkeeper', 'GOALKEEPER'), ('portiere', 'GOALKEEPER'), ('defender', 'DEFENDER'), ('back', 'DEFENDER'), ('difensore', 'DEFENDER'), ('terzino', 'DEFENDER'),
      ('libero', 'DEFENDER'), ('stopper', 'DEFENDER'), ('midfielder', 'MIDFIELDER'), ('centrocampista', 'MIDFIELDER'), ('mediano', 'MIDFIELDER'), ('regista', 'MIDFIELDER'),
      ('mezzala', 'MIDFIELDER'), ('trequartista', 'MIDFIELDER'), ('playmaker', 'MIDFIELDER'), ('forward', 'FORWARD'), ('striker', 'FORWARD'), ('winger', 'FORWARD'),
      ('attaccante', 'FORWARD'), ('punta', 'FORWARD'), ('ala', 'FORWARD'), ('centravanti', 'FORWARD')]


def line_from_wiki(s):
    s = (s or '').lower(); best = None
    for k, v in KW:
        m = re.search(r'\b' + k, s)
        if m and (best is None or m.start() < best[0]): best = (m.start(), v)
    return best[1] if best else None
