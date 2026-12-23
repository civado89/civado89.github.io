"""Converte le partite Transfermarkt (raccolte dal browser, 1995-96 -> 2000-01) nel formato delle gare ESPN usato da sa_agg.
Uso: python tm_conv.py file.json [...]  ->  ~/dl/sa/raw/tm_{y}.json (lista di gare tipo ESPN, con 'fxtm' per le posizioni)."""
import sys, os, json, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from comune import dl
R = dl('sa', 'raw')
# club Transfermarkt -> squadra ESPN (stesso id dell'archivio) quando la squadra è in Serie A anche dal 2001
SLUG = {'lazio': ('112', 'Lazio'), 'padova': (None, 'Padova'), 'sampdoria': ('2734', 'Sampdoria'), 'udinese': ('118', 'Udinese'), 'bari': ('106', 'Bari'),
        'neapel': ('114', 'Napoli'), 'florenz': ('109', 'Fiorentina'), 'turin': ('239', 'Torino'), 'inter-mailand': ('110', 'Inter'), 'vicenza': (None, 'Vicenza'),
        'juventus': ('111', 'Juventus'), 'cremonese': ('4050', 'Cremonese'), 'piacenza': ('240', 'Piacenza'), 'ac-mailand': ('103', 'Milan'), 'as-rom': ('104', 'Roma'),
        'cagliari': ('2925', 'Cagliari'), 'atalanta': ('105', 'Atalanta'), 'parma': ('115', 'Parma'), 'bologna': ('107', 'Bologna'), 'perugia': ('116', 'Perugia'),
        'reggiana': (None, 'Reggiana'), 'verona': ('119', 'Verona'), 'lecce': ('113', 'Lecce'), 'empoli': ('2574', 'Empoli'), 'brescia': ('108', 'Brescia'),
        'salernitana': ('3240', 'Salernitana'), 'venedig': ('241', 'Venezia'), 'venezia': ('241', 'Venezia'), 'reggina': ('117', 'Reggina'), 'genua': ('3263', 'Genoa'),
        'chievo': ('238', 'Chievo'), 'como': ('2572', 'Como'), 'ancona': ('2736', 'Ancona'), 'messina': ('2924', 'Messina'), 'modena': ('2573', 'Modena')}
TM2ESPN = {}   # {tm id: [espn id o None, nome]}, dai nomi delle pagine Transfermarkt


def learn(club_href):
    slug, c = club_href.split('/')[1], re.search(r'/verein/(\d+)', club_href).group(1)
    if c in TM2ESPN: return
    if slug == 'fc-turin': TM2ESPN[c] = ['239', 'Torino']; return
    for k, v in SLUG.items():
        if k in slug and not (k == 'turin' and 'juventus' in slug): TM2ESPN[c] = list(v); return
    print('club Transfermarkt sconosciuto:', slug, c); TM2ESPN[c] = [None, slug]
NAMES = {}
PMAP = {}   # id giocatore Transfermarkt -> id ESPN (da Wikidata), riempito da tm_players.py


def pid(t):
    return PMAP.get(t) or 'tm' + t


def tid(c):
    e = TM2ESPN.get(c)
    return (e[0] if e and e[0] else 'T' + c)


def score(s):
    m = re.match(r'(\d+):(\d+)', s or '')
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def date(s):
    m = re.search(r'(\d{2})/(\d{2})/(\d{2,4})', s or '')
    if not m: return None
    y = int(m.group(3)); y = y + 1900 if y < 100 and y > 50 else (y + 2000 if y < 100 else y)
    return f'{y}-{m.group(2)}-{m.group(1)}T15:00Z'


def conv(g):
    for t in g['teams']:
        for x in t['xi'] + t['bench']:
            if not x.get('id'): x['id'] = 'x' + re.sub(r'\W', '', x.get('n') or '?')
    for t in g['teams']: learn(t['club'])
    cl = [re.search(r'/verein/(\d+)', t['club']).group(1) for t in g['teams']]
    hs, as_ = score(g['score'])
    m = {'id': 'tm' + g['id'], 'date': date(g['date']), 'tm': True, 'note': [],
         'comp': [{'id': tid(cl[0]), 'ha': 'home', 'name': TM2ESPN.get(cl[0], [None, cl[0]])[1], 'score': str(hs)},
                  {'id': tid(cl[1]), 'ha': 'away', 'name': TM2ESPN.get(cl[1], [None, cl[1]])[1], 'score': str(as_)}],
         'rosters': []}
    gd = re.search(r'(\d+)\. giornata', g['date'] or '')
    m['gday'] = int(gd.group(1)) if gd else None
    for side, t in enumerate(g['teams']):
        xi = t['xi']; bench = t['bench']
        benchids = {b['id'] for b in bench}
        R_ = {}
        gk = max(xi, key=lambda x: x.get('top') or 0)
        for x in xi:
            R_[x['id']] = {'id': pid(x['id']), 'n': NAMES.get(x['id'], x['n']), 'starter': True, 'pos': 'G' if x is gk else None, 'plays': []}
        for b in bench:
            R_[b['id']] = {'id': pid(b['id']), 'n': NAMES.get(b['id'], b['n']), 'starter': False, 'pos': None, 'plays': []}
        campo = {x['id'] for x in xi}
        for e in sorted(g['subs'], key=lambda e: int(re.match(r'\d*', str(e['min'] or 0)).group(0) or 0)):
            if e['side'] != side: continue
            ps = list(dict.fromkeys(e['p']))
            # entra chi non è in campo: le panchine di Transfermarkt sono a volte incomplete (soprattutto nel 1996-97)
            fuori = [p for p in ps if p not in campo]
            inn = fuori[0] if len(ps) == 2 and len(fuori) == 1 else next((p for p in ps if p in benchids), None)
            out = next((p for p in ps if p != inn), None)
            if inn and inn not in R_: R_[inn] = {'id': pid(inn), 'n': NAMES.get(inn, inn), 'starter': False, 'pos': None, 'plays': []}
            if inn: campo.add(inn)
            t_ = f"{e['min']}'" if e['min'] else None
            if inn in R_: R_[inn]['subbedIn'] = True; R_[inn]['plays'].append({'substitution': True, 't': t_})
            if out in R_: R_[out]['subbedOut'] = True; R_[out]['plays'].append({'substitution': True, 't': t_})
        for e in g['cards']:
            if e['side'] != side or not e['p']: continue
            p = e['p'][0]; txt = (e['txt'] or '').lower()
            if p not in R_: continue
            t_ = f"{e['min']}'" if e['min'] else None
            if 'rosso' in txt and 'giallo' in txt: R_[p]['plays'] += [{'yellowCard': True, 't': t_}, {'redCard': True, 't': t_}]
            elif 'rosso' in txt: R_[p]['plays'].append({'redCard': True, 't': t_})
            else: R_[p]['plays'].append({'yellowCard': True, 't': t_})
        for e in g['goals']:
            if not e['p']: continue
            p = e['p'][0]; own = re.search(r'autogol|autoret', (e['txt'] or '').lower())   # Transfermarkt.it scrive «Autorete»
            if p in R_ and not own: R_[p]['plays'].append({'didScore': True, 't': f"{e['min']}'" if e['min'] else None})
        # posizioni: linee dal modulo Transfermarkt e dalla profondità (top), lato da left (piccolo = sinistra)
        lab = '-'.join(re.findall(r'\d', t['form'] or ''))
        fx = None
        cnt = [int(c) for c in lab.split('-')] if lab else []
        out_ = sorted([x for x in xi if x is not gk], key=lambda x: -(x.get('top') or 0))
        if sum(cnt) == 10 and len(out_) == 10 and all(x.get('top') is not None for x in out_):
            lines = []; k = 0
            for c in cnt: lines.append(out_[k:k + c]); k += c
            fx = {'f': lab, 'lines': [[[pid(x['id']), x['left']] for x in L] for L in lines]}
            # reparto per il ruolo: prima linea difesa, ultima attacco, il resto centrocampo
            for li, L in enumerate(lines):
                for x in L: R_[x['id']]['pos'] = 'D' if li == 0 else ('F' if li == len(lines) - 1 else 'M')
        m['rosters'].append({'team': tid(cl[side]), 'ha': 'home' if side == 0 else 'away', 'formation': lab or None, 'fxtm': fx,
                             'coach': (t.get('coach') or {}).get('n'), 'roster': list(R_.values())})
    return m


def main(files):
    G = {}
    for f in files:
        for k, v in json.load(open(f)).items():
            if k.startswith('m') and len(v.get('teams', [])) == 2: G[v['id']] = v
    pm = os.path.join(dl('sa'), 'tm_players.json')
    if os.path.exists(pm): PMAP.update({k: v['espn'] for k, v in json.load(open(pm)).items() if v.get('espn')})
    # nome completo: il più lungo visto (in panchina Transfermarkt scrive nome e cognome, in campo spesso solo il cognome)
    for g in G.values():
        for t in g['teams']:
            for x in t['xi'] + t['bench']:
                n = (x.get('n') or '').strip()
                if x.get('id') and n and not n.endswith('.') and len(n) > len(NAMES.get(x['id'], '')): NAMES[x['id']] = n
    pm2 = os.path.join(dl('sa'), 'tm_names.json')
    if os.path.exists(pm2): NAMES.update(json.load(open(pm2)))   # etichette Wikidata
    by = collections.defaultdict(list)
    for g in G.values(): by[g['y']].append(conv(g))
    for y, L in sorted(by.items()):
        L.sort(key=lambda m: (m['date'] or '', m['id']))
        json.dump(L, open(f'{R}/tm_{y}.json', 'w'), ensure_ascii=False)
        print(y, len(L), 'gare', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
