"""Aggrega le gare ESPN di una stagione di Serie A: squadre, giocatori, minuti, moduli, titolari, risultati.

Riusa il motore della Champions (core.py = agg.py della Champions): le gare ESPN vengono
tradotte nella stessa struttura (distinta con reparto del giocatore, posizioni in campo,
minuti) e poi passano per team_season, che sceglie modulo tipo, ruoli e titolari.
"""
import sys, os, json, re, collections, gzip
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from comune import dl, oggi
import datetime
oggi_d = datetime.date.today
import core
from core import LINE, CANON, CRANK, team_season, formation_rep
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'ruoli'))
import calcio

H = dl('sa'); R = H + '/raw'
LG = 'ita.1'

# ---------------------------------------------------------------- nomi delle squadre (senza sponsor, in italiano)
NAMEFIX = {'AC Milan': 'Milan', 'Internazionale': 'Inter', 'AS Roma': 'Roma', 'Hellas Verona': 'Verona', 'Chievo Verona': 'Chievo',
           'SPAL': 'SPAL', 'Spal': 'SPAL', 'Parma Calcio 1913': 'Parma', 'Parma FC': 'Parma', 'AC Monza': 'Monza', 'US Lecce': 'Lecce',
           'US Salernitana': 'Salernitana', 'Salernitana': 'Salernitana', 'Benevento': 'Benevento', 'US Cremonese': 'Cremonese',
           'Venezia': 'Venezia', 'Frosinone': 'Frosinone', 'Sassuolo': 'Sassuolo', 'Pisa': 'Pisa', 'Como': 'Como',
           'Ancona': 'Ancona', 'Siena': 'Siena', 'Livorno': 'Livorno', 'Lazio': 'Lazio', 'Napoli': 'Napoli', 'Juventus': 'Juventus',
           'Fiorentina': 'Fiorentina', 'Palermo': 'Palermo', 'Atalanta': 'Atalanta', 'Torino': 'Torino', 'Bologna': 'Bologna',
           'Genoa': 'Genoa', 'Sampdoria': 'Sampdoria', 'Udinese': 'Udinese', 'Cagliari': 'Cagliari', 'Empoli': 'Empoli',
           'Reggina': 'Reggina', 'Messina': 'Messina', 'Treviso': 'Treviso', 'Ascoli': 'Ascoli', 'Catania': 'Catania',
           'Brescia': 'Brescia', 'Perugia': 'Perugia', 'Piacenza': 'Piacenza', 'Modena': 'Modena', 'Lecce': 'Lecce',
           'Bari': 'Bari', 'Novara': 'Novara', 'Pescara': 'Pescara', 'Carpi': 'Carpi', 'Crotone': 'Crotone'}


def tname(n):
    return NAMEFIX.get(n, n)


# ---------------------------------------------------------------- utilità
def ld(fn):
    try: return json.load(open(fn))
    except Exception: return None


def minute(t):
    """"90'+4'" -> 90, "45'" -> 45"""
    if not t: return None
    m = re.match(r"\s*(\d+)", str(t))
    return int(m.group(1)) if m else None


GEN = {'G': 0, 'D': 1, 'M': 2, 'F': 3}
# posizione ESPN -> (reparto, profondità, lato 0=destra 1=sinistra)
DET = {
    'G': (0, 0, .5),
    'LB': (1, 1, 1), 'RB': (1, 1, 0), 'CD': (1, 1, .5), 'CD-L': (1, 1, .7), 'CD-R': (1, 1, .3), 'SW': (1, .9, .5),
    'LWB': (2, 2.5, 1), 'RWB': (2, 2.5, 0),
    'DM': (2, 2, .5), 'DM-L': (2, 2, .7), 'DM-R': (2, 2, .3),
    'CM': (2, 3, .5), 'CM-L': (2, 3, .65), 'CM-R': (2, 3, .35), 'LCM': (2, 3, .65), 'RCM': (2, 3, .35), 'LM': (2, 3, 1), 'RM': (2, 3, 0),
    'AM': (2, 4, .5), 'AM-L': (2, 4, .9), 'AM-R': (2, 4, .1),
    'CF-L': (3, 4.8, .65), 'CF-R': (3, 4.8, .35), 'LCF': (3, 4.8, .65), 'RCF': (3, 4.8, .35), 'LF': (3, 4.9, 1), 'RF': (3, 4.9, 0),
    'F': (3, 5, .5), 'CF': (3, 5, .5), 'ST': (3, 5, .5)}
LINEN = ['GOALKEEPER', 'DEFENDER', 'MIDFIELDER', 'FORWARD']


def line_of(pos):
    if pos in GEN: return GEN[pos]
    if pos in DET: return DET[pos][0]
    return None


def canon(lab):
    """Etichetta ESPN -> modulo della lista CANON e raggruppamento delle linee (indici)."""
    cnt = [int(x) for x in lab.split('-')]
    if lab in CRANK: return lab, [[k] for k in range(len(cnt))]
    best = None
    for k in (4, 3):
        if best: break
        if len(cnt) < k: continue
        for part in core._partitions(len(cnt), k):
            if part[0] != (0, 1): continue   # la difesa non si fonde con il centrocampo
            c = [sum(cnt[a:b]) for a, b in part]
            l = '-'.join(map(str, c))
            if l in CRANK and (best is None or CRANK[l] < best[0]): best = (CRANK[l], l, [list(range(a, b)) for a, b in part])
    return (best[1], best[2]) if best else (None, None)


def formation_espn(lab, starters):
    """starters: [(pid,pos)] senza portiere. Restituisce (modulo, {pid:(linea,x,y)}) o None.
    Fino a 2 titolari con posizione generica (D/M/F o mancante) vengono messi nel buco del modulo."""
    if not lab or len(starters) != 10: return None
    try: cnt = [int(x) for x in lab.split('-')]
    except ValueError: return None
    if sum(cnt) != 10: return None
    F, groups = canon(lab)
    if not F: return None
    known = sorted([t for t in starters if t[1] in DET and DET[t[1]][0] > 0], key=lambda t: DET[t[1]][1])
    unk = [t for t in starters if not (t[1] in DET and DET[t[1]][0] > 0)]
    if len(unk) > 2 or any(t[1] == 'G' for t in unk): return None
    import itertools
    best = None
    for ins in itertools.combinations_with_replacement(range(len(known) + 1), len(unk)):
        order = list(known)
        for k, pos in sorted(zip(ins, range(len(unk))), reverse=True): order.insert(k, unk[pos])
        lines = []; k = 0
        for c in cnt: lines.append(order[k:k + c]); k += c
        cost = 0
        for L in lines:
            d = [DET[p][1] for _, p in L if p in DET]
            if d: cost += max(d) - min(d)
        for li, L in enumerate(lines):
            for pid, p in L:
                if p in GEN:   # reparto generico incoerente con la linea: piccola penalità
                    gl = GEN[p]; want = 1 if li == 0 else 3 if li == len(lines) - 1 else 2
                    cost += 0.01 * abs(gl - want)
        if best is None or cost < best[0]: best = (cost, lines)
    lines = best[1]
    merged = [sum((lines[i] for i in g), []) for g in groups]
    pos = {}
    n = len(merged)
    for li, L in enumerate(merged):
        L = sorted(L, key=lambda t: DET[t[1]][2] if t[1] in DET else .5)  # da destra a sinistra
        y = 280 + li * (520 / (n - 1))
        for j, (pid, p) in enumerate(L):
            x = 500 if len(L) == 1 else round(1000 * (j + 1) / (len(L) + 1))
            pos[pid] = (li, x, round(y))
    return F, pos


def formation_tm(t):
    """Modulo e posizioni da Transfermarkt: linee già divise per profondità, lato da 'left' (piccolo = sinistra)."""
    F, groups = canon(t['f'])
    if not F: return None
    merged = [sum((t['lines'][i] for i in g), []) for g in groups]
    pos = {}; n = len(merged)
    for li, L in enumerate(merged):
        L = sorted(L, key=lambda q: -q[1])   # da destra a sinistra
        y = 280 + li * (520 / (n - 1))
        for j, (pid, _) in enumerate(L):
            x = 500 if len(L) == 1 else round(1000 * (j + 1) / (len(L) + 1))
            pos[pid] = (li, x, round(y))
    return F, pos


# ---------------------------------------------------------------- ruoli dei giocatori (reparto stabile per tutto l'archivio)
def roles():
    f = H + '/roles.json'
    return json.load(open(f)) if os.path.exists(f) else {}


def build_roles(years):
    """Reparto più frequente di ogni giocatore da tutte le distinte ESPN (posizione generica o di gara)."""
    C = collections.defaultdict(collections.Counter)
    for y in years:
        ms = season_matches(y) if y < 2001 else [ld(f"{R}/m/{e['id']}.json") for e in ld(f'{R}/{LG}_{y}.json') or []]
        for m in ms:
            if not m: continue
            for r in m['rosters']:
                for p in r['roster']:
                    l = line_of(p.get('pos'))
                    if l is not None and p.get('id'): C[p['id']][l] += 2 if p['pos'] in GEN else 1
    out = {pid: LINEN[c.most_common(1)[0][0]] for pid, c in C.items()}
    ex = ld(H + '/roles_extra.json') or {}   # Wikidata / Wikipedia per chi non ha mai un ruolo ESPN
    for k, v in ex.items(): out.setdefault(k, v)
    # la voce Wikipedia corregge i reparti ESPN chiaramente sbagliati (es. Perrotta attaccante)
    for k, v in core.WP.items():
        if k in out: out[k] = LINEN['PDCA'.index(calcio.correggi('PDCA'[LINEN.index(out[k])], v))]
    out.update({k: v for k, v in MAN.items() if '|' not in k})
    json.dump(out, open(H + '/roles.json', 'w'))
    return out


# Correzioni di reparto verificate: "id" (tutte le stagioni) o "AAAA-AA|Squadra|id" (una stagione sola); dopo il reparto c'è il nome
MAN = {k: v.split()[0] for k, v in (ld(os.path.join(HERE, 'ruoli_manuali.json')) or {}).items() if not k.startswith('_')}
# id ESPN che in una stagione appartengono in realtà a un giocatore già presente con un altro id (campo «id» di nomi_corretti.json)
IDFIX = {k: v for k, v in (ld(os.path.join(HERE, 'nomi_corretti.json')) or {}).items() if v.get('id')}
# stagioni in cui il modulo si ricava dai reparti: lì conta il reparto della singola distinta, non quello prevalente in carriera
ANNI_REPARTI = range(2001, 2009)
STESSO = ld(os.path.join(HERE, 'stessa_persona.json')) or {}   # {id: id da tenere}: la stessa persona con due id in stagioni diverse


def ruoli_stagione(ms):
    """{(id squadra, id giocatore): reparto prevalente nelle distinte ESPN di quella stagione}"""
    C = collections.defaultdict(collections.Counter)
    for m in ms:
        for r in m['rosters']:
            for p in r['roster']:
                l = line_of(p.get('pos'))
                if l is not None and p.get('id'): C[r['team'], p['id']][l] += 2 if p.get('starter') else 1
    return {k: LINEN[c.most_common(1)[0][0]] for k, c in C.items()}


def reparto(pid, pos, stagione, fisso, carriera):
    """Reparto di un giocatore in una gara: correzione verificata, poi distinta, poi stagione, poi carriera."""
    if fisso: return fisso
    l = line_of(pos)
    if l is None: return stagione or carriera
    # un portiere resta portiere e un giocatore di movimento non lo diventa per una sola distinta sbagliata
    if stagione and (l == 0) != (stagione == 'GOALKEEPER'): return stagione
    return LINEN[l]


# ---------------------------------------------------------------- una gara ESPN -> struttura tipo UEFA
def side(m, r, GP, RS=None, lab=''):
    """Distinta di una squadra: titolari (field), panchina (bench), minuti, gol, cartellini."""
    tm = next((tname(c['name']) for c in m['comp'] if c['id'] == r['team']), '')
    by = collections.OrderedDict(); orig = {}
    veri = {p.get('id') for p in r['roster']}
    for p in r['roster']:
        pid = p.get('id')
        if not pid: continue
        fx = IDFIX.get(f'{lab}|{tm}|{pid}')
        if fx and pid in core.SEGNAPOSTO and (line_of(p.get('pos')) != 0 or not p.get('starter') or fx['id'] in veri): fx = None   # il segnaposto è lui solo da portiere titolare
        if fx: orig[fx['id']] = pid; pid = fx['id']; p = dict(p, id=pid, n=fx['n'])
        q = by.setdefault(pid, {'id': pid, 'n': p.get('n') or '', 'st': False, 'pos': None, 'no': p.get('jersey'), 'plays': [], 'in': False, 'out': False})
        if p.get('starter') and not p.get('subbedIn'):
            q['st'] = True; q['pos'] = p.get('pos')
        if p.get('subbedIn'): q['in'] = True
        if p.get('subbedOut'): q['out'] = True
        for x in p.get('plays') or []:
            if x not in q['plays']: q['plays'].append(x)
        q['no'] = q['no'] or p.get('jersey')
    field, bench = [], []
    for pid, q in by.items():
        role = tipo = GP.get(pid)
        if RS is not None:
            fisso = MAN.get(f'{lab}|{tm}|{orig.get(pid, pid)}') or MAN.get(pid)
            if pid in core.SEGNAPOSTO: role = tipo = fisso
            else: tipo = fisso or RS.get((r['team'], orig.get(pid, pid))) or role
            role = role if pid in core.SEGNAPOSTO else reparto(pid, q['pos'] if q['st'] else None, RS.get((r['team'], orig.get(pid, pid))), fisso, role)
        elif q['st'] and line_of(q['pos']) == 0: role = tipo = 'GOALKEEPER'
        pl = {'id': pid, 'internationalName': q['n'], 'fieldPosition': role, 'espn': q['pos'], 'reparto': tipo}
        (field if q['st'] else bench).append({'player': pl, 'jerseyNumber': q['no'], 'q': q})
    # un solo portiere tra i titolari
    gks = [x for x in field if x['player']['fieldPosition'] == 'GOALKEEPER']
    if len(gks) > 1:
        keep = next((x for x in gks if line_of(x['q']['pos']) == 0), gks[0])
        for x in gks:
            if x is not keep: x['player']['fieldPosition'] = None
    return field, bench


def minutes(field, bench, end=90):
    res = {}
    for x in field + bench:
        q = x['q']; st = 1 if x in field else 0
        on = 0 if st else None; off = None; g = yc = rc = 0
        for p in q['plays']:
            mi = min(end, minute(p.get('t')) or 0)
            if p.get('substitution'):
                if st or on is not None: off = mi if off is None else off
                else: on = mi
            if p.get('redCard'):
                rc += 1
                if off is None: off = mi
            if p.get('yellowCard'): yc += 1
            if (p.get('didScore') or (p.get('scoringPlay') and not p.get('didAssist'))) and not p.get('ownGoal'): g += 1
        if not st and on is None and q['in']: on = 75   # entrato senza minuto
        if st and off is None and q['out']: off = 70
        played = on is not None
        mins = max(1, (off if off is not None else end) - on) if played else 0
        res[q['id']] = dict(p=x, st=st, min=mins, g=g if played else 0, yc=yc, rc=rc, pl=1 if played else 0)
    return res


# Distinte ESPN vuote, segnaposto o con un numero di titolari diverso da 11: chi ha giocato, da calcio-seriea.net (fino al 2004-05)
# e Foot Mercato (dal 2005-06). "gara|squadra": {"xi": titolari, "in": {entrato: minuto}, "out": {uscito: minuto},
# "p": {chi manca nella distinta ESPN: [nome, maglia, gol, gialli, minuto del rosso]}}
DISTINTE = {k: v for k, v in (ld(os.path.join(HERE, 'distinte_integrate.json')) or {}).items() if not k.startswith('_')}


def integra(m):
    """Corregge titolari e cambi di una gara con DISTINTE; reparti, gol e cartellini restano di ESPN per chi era già in distinta."""
    for c in m['comp']:
        d = DISTINTE.get(f"{m['id']}|{c['id']}")
        if not d: continue
        r = next((r for r in m['rosters'] if r['team'] == c['id']), None)
        if not r: r = {'team': c['id'], 'ha': c['ha'], 'formation': None, 'roster': []}; m['rosters'].append(r)
        nuovi = d.get('p', {}); by = {}
        for p in r['roster']:
            i = p.get('id')
            if not i or i in core.SEGNAPOSTO and i not in nuovi: continue
            q = by.setdefault(i, dict(p, plays=[]))
            if p.get('starter') and not p.get('subbedIn') or line_of(q.get('pos')) is None: q['pos'] = p.get('pos')
            q['plays'] += [x for x in p.get('plays') or [] if not x.get('substitution') and x not in q['plays']]
        for i, (n, no, g, yc, rosso) in nuovi.items():
            by[i] = {'id': i, 'n': n, 'jersey': no, 'pos': None, 'plays': [{'scoringPlay': True, 'didScore': True, 't': '1', 'k': k} for k in range(g)] + [{'yellowCard': True, 't': '1', 'k': k} for k in range(yc)]}
            if rosso is not None: by[i]['plays'].append({'redCard': True, 't': str(rosso)})
        for i, q in by.items():
            q['starter'] = i in d['xi']; q['subbedIn'] = i in d['in']; q['subbedOut'] = i in d['out']
            for k in ('in', 'out'):
                if i in d[k] and d[k][i] is not None: q['plays'].append({'substitution': True, 't': str(d[k][i]), 'k': k})
        r['roster'] = list(by.values())
    return m


# Errori di ESPN corretti con calcio-seriea.net: "punteggio" {gara: [casa, trasferta]}; "giocate" {gara data ancora «da giocare»: data};
# "eventi" {"gara|squadra": {"gol": {giocatore: [minuti]}, "gialli": [giocatori], "rossi": {giocatore: minuto},
# "in"/"out": {giocatore: minuto}}}: i gol sostituiscono quelli di ESPN (mancavano soprattutto i rigori, o erano ripetuti),
# cartellini e cambi si aggiungono dove ESPN non ne ha nessuno.
CORRETTE = ld(os.path.join(HERE, 'gare_corrette.json')) or {}


def correggi(m):
    if m['id'] in CORRETTE.get('punteggio', {}):
        for c in m['comp']: c['score'] = str(CORRETTE['punteggio'][m['id']][0 if c['ha'] == 'home' else 1])
    for r in m['rosters']:
        e = CORRETTE.get('eventi', {}).get(f"{m['id']}|{r['team']}")
        if not e: continue
        fatti = set()
        for p in r['roster']:
            i = p.get('id'); p['plays'] = [q for q in p.get('plays') or [] if q.get('ownGoal') or not (q.get('didScore') or q.get('scoringPlay') and not q.get('didAssist'))]
            if i in fatti: continue
            fatti.add(i)
            p['plays'] += [{'didScore': True, 'scoringPlay': True, 't': t, 'k': k} for k, t in enumerate(e['gol'].get(i, []))]
            if i in e.get('gialli', []): p['plays'].append({'yellowCard': True, 't': '1'})
            for k, su in (('in', 'subbedIn'), ('out', 'subbedOut')):
                if i in e.get(k, {}): p[su] = True; p['plays'].append({'substitution': True, 't': str(e[k][i]), 'k': k})
            if i in e.get('rossi', {}): p['plays'].append({'redCard': True, 't': str(e['rossi'][i])})
    return m


# Distinte 2001-02 -> 2008-09 da Global Sports Archive (titolari, cambi, gol, cartellini) e posizioni in campo: vedi gsa_conv.py.
# "gare" {"gara|squadra": {xi, pan, no, pos, sub [[minuto, entra, esce]], gol {id: [minuti]}, gia [id], ros {id: minuto}}}: sostituiscono ESPN;
# "campo" {"gara|squadra": [modulo, [dieci id dalla difesa all'attacco, da destra a sinistra], 1 dichiarato / 0 ricostruito]}; "nomi" {id: nome}
def _ld_gz(fn):
    try: return json.load(gzip.open(os.path.join(HERE, fn), 'rt', encoding='utf-8'))
    except OSError: return {}


GSA = _ld_gz('gare_2001_2009.json.gz')


def id_pagina(lab, tm, i):
    """id ESPN -> id usato nella pagina (nomi_corretti.json)"""
    if i in core.SEGNAPOSTO: return None
    fx = IDFIX.get(f'{lab}|{tm}|{i}') or IDFIX.get(i); i = fx['id'] if fx else i
    return STESSO.get(i, i)


def da_gsa(ms, y):
    """Sostituisce le distinte ESPN con quelle di GSA dove sono piu' affidabili. Restano di ESPN il reparto di chi era già
    in distinta e l'id originale del giocatore, così le correzioni per id (nomi_corretti, ruoli_manuali) valgono ancora."""
    gare = GSA.get('gare') or {}
    if not gare or not 2001 <= y <= 2008: return ms
    lab = f'{y}-{str(y + 1)[2:]}'; orig = {}
    for m in ms:   # id della pagina -> id ESPN più usato in quella squadra
        for c in m['comp']:
            for r in m['rosters']:
                if r['team'] != c['id']: continue
                for p in r['roster']:
                    g = p.get('id') and id_pagina(lab, tname(c['name']), p['id'])
                    if g: orig.setdefault((c['id'], g), collections.Counter())[p['id']] += 1
    orig = {k: v.most_common(1)[0][0] for k, v in orig.items()}
    for m in ms:
        for c in m['comp']:
            q = gare.get(f"{m['id']}|{c['id']}"); tm = tname(c['name'])
            r = next((r for r in m['rosters'] if r['team'] == c['id']), None)
            if not q:
                for p in (r or {}).get('roster', []):   # un solo id per giocatore in tutta la stagione
                    g = p.get('id') and id_pagina(lab, tm, p['id'])
                    if g: p['id'] = orig[c['id'], g]
                continue
            if not r: r = {'team': c['id'], 'ha': c['ha'], 'formation': None, 'roster': []}; m['rosters'].append(r)
            esp = {}
            for p in r['roster']:
                g = p.get('id') and id_pagina(lab, tm, p['id'])
                if g and (g not in esp or p.get('starter')): esp[g] = p
            new = []; tutti = q['xi'] + q['pan']
            for k, i in enumerate(tutti):
                e = esp.get(i, {}); pos = e.get('pos')
                if line_of(pos) is None or (line_of(pos) == 0) != (q['pos'][k] == 'G'): pos = q['pos'][k]
                new.append({'id': orig.get((c['id'], i), i), 'n': e.get('n') or GSA['nomi'].get(i, ''), 'jersey': q['no'][k] or e.get('jersey'), 'pos': pos,
                            'starter': k < len(q['xi']), 'subbedIn': False, 'subbedOut': False, 'plays': [], '_i': i})
            di = {p['_i']: p for p in new}
            for mi, dentro, fuori in q['sub']:
                for i, su in ((dentro, 'subbedIn'), (fuori, 'subbedOut')):
                    if i: di[i][su] = True; di[i]['plays'].append({'substitution': True, 't': str(mi), 'k': su})
            for i, tt in q['gol'].items(): di[i]['plays'] += [{'didScore': True, 'scoringPlay': True, 't': str(t), 'k': k} for k, t in enumerate(tt)]
            for i in q['gia']: di[i]['plays'].append({'yellowCard': True, 't': '1'})
            for i, t in q['ros'].items(): di[i]['plays'].append({'redCard': True, 't': str(t)})
            r['roster'] = new
    return ms


def formation_campo(q, pids):
    """Modulo e posizioni da GSA['campo']; None se gli undici non coincidono con la distinta."""
    f, ordine = q[0], q[1]
    if f not in CRANK or set(ordine) != set(pids): return None
    cnt = [int(x) for x in f.split('-')]; pos = {}; k = 0
    for li, n in enumerate(cnt):
        for j in range(n): pos[pids[ordine[k]]] = (li, 500 if n == 1 else round(1000 * (j + 1) / (n + 1)), round(280 + li * (520 / (len(cnt) - 1)))); k += 1
    return f, pos


def season_matches(y):
    if y < 2001:   # 1995-96 -> 2000-01: Transfermarkt (tm_conv.py)
        return [m for m in (ld(f'{R}/tm_{y}.json') or []) if m['comp'][0]['score'] not in (None, 'None')]
    evs = ld(f'{R}/{LG}_{y}.json') or []
    out = []
    for e in evs:
        c = e['competitions'][0]
        giocata = CORRETTE.get('giocate', {}).get(e['id'])
        if not c['status']['type'].get('completed') and not giocata: continue
        m = ld(f"{R}/m/{e['id']}.json")
        if giocata and not (m or {}).get('comp'):
            m = {'id': e['id'], 'date': giocata, 'note': [], 'rosters': [],
                 'comp': [{'id': x['team']['id'], 'ha': x['homeAway'], 'name': x['team']['displayName'], 'score': '0'} for x in c['competitors']]}
        if not m or len(m.get('comp', [])) != 2: continue
        out.append(correggi(integra(m)))
    seen = set(); res = []
    for m in sorted(out, key=lambda m: m['date']):
        if m['id'] in seen: continue
        seen.add(m['id']); res.append(m)
    return da_gsa(res, y)


def season(y, GP):
    ms = season_matches(y)
    teams = {}; games = collections.defaultdict(list)
    first = {}
    RS = ruoli_stagione(ms) if y in ANNI_REPARTI else None
    lab = f'{y}-{str(y + 1)[2:]}'
    for m in ms:
        H_ = next(c for c in m['comp'] if c['ha'] == 'home'); A_ = next(c for c in m['comp'] if c['ha'] == 'away')
        pair = tuple(sorted((H_['id'], A_['id'])))
        st = 'R' if pair in first else 'A'; first.setdefault(pair, m['id'])
        for t in (H_, A_): teams.setdefault(t['id'], t['name'])
        for me, op in ((H_, A_), (A_, H_)):
            r = next((x for x in m['rosters'] if x['team'] == me['id']), None)
            field, bench = side(m, r, GP, RS, lab) if r else ([], [])
            pl = minutes(field, bench) if field else {}
            fx = None
            campo = (GSA.get('campo') or {}).get(f"{m['id']}|{me['id']}")
            if campo and len(field) == 11:
                fx = formation_campo(campo, {id_pagina(lab, tname(me['name']), x['player']['id']) or x['player']['id']: x['player']['id'] for x in field if x['player']['fieldPosition'] != 'GOALKEEPER'})
            elif r and r.get('fxtm') and len(field) == 11:
                fx = formation_tm(r['fxtm'])
            elif r and r.get('formation') and len(field) == 11:
                outf = [(x['player']['id'], x['q']['pos']) for x in field if x['player']['fieldPosition'] != 'GOALKEEPER' or line_of(x['q']['pos']) != 0]
                fx = formation_espn(r['formation'], outf)
            fr = formation_rep(field) if field else None
            try: gf, ga = int(me['score']), int(op['score'])
            except (TypeError, ValueError): gf = ga = None
            games[me['id']].append(dict(fxr=None, inc=len(field) == 10, field=field, id=m['id'], d=m['date'][:10], st=st, opp=op['id'], home=me['ha'] == 'home',
                                        gf=gf, ga=ga, pl=pl, fx=fx, fr=fr, co=[], espnf=(r or {}).get('formation')))
    return ms, teams, games


# ---------------------------------------------------------------- classifica ufficiale (ESPN standings, con penalizzazioni)
def standings(y):
    d = ld(f'{R}/st_{y}.json')
    if not d: return None
    try: E = d['children'][0]['standings']['entries']
    except (KeyError, IndexError): return None
    rows = []
    for x in E:
        s = {k['name']: k.get('value') for k in x['stats']}
        rows.append(dict(id=x['team']['id'], rank=int(s.get('rank') or 0), w=int(s.get('wins') or 0), d=int(s.get('ties') or 0), l=int(s.get('losses') or 0),
                         gf=int(s.get('pointsFor') or 0), ga=int(s.get('pointsAgainst') or 0), pts=int(s.get('points') or 0),
                         ded=s.get('deductions'), note=(x.get('note') or {}).get('description') or ''))
    rows.sort(key=lambda r: r['rank'])
    return rows


ZONE = [('Champions League qualifying', 'Q'), ('Champions League', 'L'), ('Europa Conference', 'K'), ('Europa League', 'E'), ('UEFA Cup', 'E'), ('Conference League', 'K'),
        ('Relegat', 'R')]
# casi che ESPN non dà: 2001-02 senza classifica (zone europee), squadre salve allo spareggio
ZMAN = {2001: {1: 'L', 2: 'L', 3: 'Q', 4: 'Q', 5: 'E', 6: 'E', 'Parma': 'E'}}
# penalizzazioni nelle stagioni senza classifica ESPN (id squadra: punti)
PEN_MAN = {1998: {'2574': 2}}
SALVE = {1996: ['Piacenza'], 2000: ['Verona'], 2002: ['Reggina'], 2004: ['Parma'], 2022: ['Verona']}


def teams_of(y):
    out = set()
    for m in season_matches(y):
        for c in m['comp']: out.add(c['id'])
    return out


def table_from_games(ms):
    T = {}
    for m in ms:
        H_ = next(c for c in m['comp'] if c['ha'] == 'home'); A_ = next(c for c in m['comp'] if c['ha'] == 'away')
        try: h, a = int(H_['score']), int(A_['score'])
        except (TypeError, ValueError): continue
        for me, gf, ga in ((H_, h, a), (A_, a, h)):
            r = T.setdefault(me['id'], dict(id=me['id'], w=0, d=0, l=0, gf=0, ga=0, pts=0, ded=0, note=''))
            r['gf'] += gf; r['ga'] += ga
            if gf > ga: r['w'] += 1; r['pts'] += 3
            elif gf == ga: r['d'] += 1; r['pts'] += 1
            else: r['l'] += 1
    rows = sorted(T.values(), key=lambda r: (-r['pts'], -(r['gf'] - r['ga']), -r['gf']))
    for k, r in enumerate(rows): r['rank'] = k + 1
    return rows


def zone(note):
    for k, v in ZONE:
        if note.startswith(k): return v
    return ''


def build(y, GP):
    end = y + 1
    ms, teams, games = season(y, GP)
    code = lambda tid: 'I' + str(tid)
    rows = standings(y)
    if not rows:
        rows = table_from_games(ms)
        for r in rows: r['pts'] -= PEN_MAN.get(y, {}).get(r['id'], 0)
        rows.sort(key=lambda r: (-r['pts'], -(r['gf'] - r['ga']), -r['gf']))
        for k, r in enumerate(rows): r['rank'] = k + 1
    nteams = len(teams)
    t0 = oggi_d()
    live = y >= (t0.year if t0.month >= 7 else t0.year - 1)
    # tabellone: risultato di ogni coppia (casa, trasferta)
    grid = {}
    for m in ms:
        H_ = next(c for c in m['comp'] if c['ha'] == 'home'); A_ = next(c for c in m['comp'] if c['ha'] == 'away')
        grid[code(H_['id']) + '|' + code(A_['id'])] = [H_['score'], A_['score'], m['date'][:10]]
    table = [[code(r['id']), r['w'], r['d'], r['l'], r['gf'], r['ga'], r['pts'], zone(r['note']), r['w'] * 3 + r['d'] - r['pts']] for r in rows]
    if not live:
        nxt = teams_of(y + 1)
        for k, r in enumerate(rows):
            z = table[k]
            if z[7] == 'R' and nxt and r['id'] in nxt: z[7] = ''
            if nxt and r['id'] not in nxt and k >= len(rows) // 2: z[7] = 'R'
            nm = tname(teams.get(r['id'], ''))
            if nm in SALVE.get(y, []): z[7] = 'S'
            zm = ZMAN.get(y, {})
            if k + 1 in zm: z[7] = zm[k + 1]
            if nm in zm: z[7] = zm[nm]
    res = {'tab': table, 'grid': grid, 'n': nteams}
    if y == 2004: res['note'] = 'Scudetto revocato alla Juventus nel 2006 (Calciopoli) e non assegnato; la classifica è quella sul campo.'
    if y == 2005: res['note'] = 'Classifica dopo le sentenze di Calciopoli (Juventus ultima e retrocessa, penalizzazioni a Fiorentina, Lazio e Milan): scudetto assegnato all\'Inter.'
    if live: res['note'] = f'Stagione in corso: dati aggiornati alle gare giocate al {oggi()}.'
    T = []; CL = {}
    pos_of = {r[0]: k + 1 for k, r in enumerate(table)}
    for tid, G in games.items():
        c = code(tid)
        CL[c] = {'n': tname(teams[tid]), 'cr': f'https://a.espncdn.com/i/teamlogos/soccer/500/{tid}.png' if not str(tid).startswith('T') else f'https://tmssl.akamaized.net/images/wappen/head/{tid[1:]}.png', 'cc': ''}
        ts = team_season(end, tid, G, None)
        ALTF = []
        if ts['mode'] in ('xy', 'rep') and not ts['incall']:
            for f_, nf in ts['fc'][1:6]:
                sub = [g for g in G if g['fx'] and g['fx'][0] == f_] if ts['mode'] == 'xy' else [g for g in G if g['fr'] == f_]
                if not sub: continue
                ALTF.append((f_, team_season(end, tid, sub, None, forceF=f_, forceMode=ts['mode'])))
        w = sum(1 for g in G if g['gf'] is not None and g['gf'] > g['ga']); d = sum(1 for g in G if g['gf'] is not None and g['gf'] == g['ga']); l = sum(1 for g in G if g['gf'] is not None and g['gf'] < g['ga'])
        gf = sum(g['gf'] or 0 for g in G); ga = sum(g['ga'] or 0 for g in G)
        P = ts['P']

        def pk(p):
            i = p['info']; gp = p['gp']
            rep = i.get('reparto') if y in ANNI_REPARTI else i.get('fieldPosition')
            return [p['id'], i.get('internationalName') or '', (core.LINEC[LINE[rep]] if rep in LINE else ''), None, '', '',
                    (p['no'].most_common(1)[0][0] if p['no'] else '') or '', gp, p['gs'],
                    round(p['min'] / gp, 1) if gp else 0, p['g'], p['yc'], p['rc'], p['min'], p['sq'], p['slot'], p['st'], core.side_of(p['id']), p['alt'], '']
        P.sort(key=lambda p: (-p['st'], -p['gs'], -p['min']))
        pp = [pk(p) for p in P if p['gp'] > 0 or p['sq'] > 0]
        idx = {x[0]: k for k, x in enumerate(pp)}
        alt = []
        for f_, a in ALTF:
            rr = [[idx[q['id']], q['slot'], q['st'], q['gp'], q['gs'], round(q['min'] / q['gp'], 1) if q['gp'] else 0, q['g'], q['alt']] for q in a['P'] if q['id'] in idx and (q['gp'] or q['st'])]
            alt.append({'f': f_, 'sl': [[s_['l'], s_['li'], s_['x'], s_['y']] for s_ in a['slots']], 'p': rr})
        PH = {}
        for k in ('A', 'R'):
            gg = [g for g in G if g['st'] == k and g['gf'] is not None]
            prow = []
            for p in P:
                if p['id'] not in idx: continue
                x = [0, 0, 0, 0, 0, 0]
                for g in gg:
                    r_ = g['pl'].get(p['id'])
                    if r_ and r_['pl']: x[0] += 1; x[1] += r_['st']; x[2] += r_['min']; x[3] += r_['g']; x[4] += r_['yc']; x[5] += r_['rc']
                if x[0]: prow.append([idx[p['id']], x[0], x[1], round(x[2] / x[0], 1), x[3], x[4], x[5], x[2]])
            if prow and gg: PH[k] = {'w': sum(g['gf'] > g['ga'] for g in gg), 'd': sum(g['gf'] == g['ga'] for g in gg), 'l': sum(g['gf'] < g['ga'] for g in gg), 'gf': sum(g['gf'] for g in gg), 'ga': sum(g['ga'] for g in gg), 'p': prow}
        if len(PH) < 2: PH = {}
        pos = pos_of.get(c)
        r_ = ''
        if pos and not live:
            r_ = 'C' if pos == 1 else next((x[7] for x in table if x[0] == c), '') or 'M'
        q = [GSA['campo'][k][2] for k in (f"{g['id']}|{tid}" for g in G if g['fx']) if k in (GSA.get('campo') or {})]
        T.append({'c': c, 'n': tname(teams[tid]), 'w': w, 'd': d, 'l': l, 'gf': gf, 'ga': ga, 'r': r_, 'pos': pos, 'co': [],
                  'f': ts['F'], 'fc': ts['fc'][:6], 'af': alt, 'inc': ts['inc'], 'incall': 1 if ts['incall'] else 0, 'mode': ts['mode'],
                  'sl': [[s['l'], s['li'], s['x'], s['y']] for s in ts['slots']], 'p': pp, 'ph': PH,
                  'mv': {'a': [], 'd': [], 'c': []}, '_dates': [g['d'] for g in G],
                  'fl': {p['id']: [p['first'], p['last']] for p in P},
                  **({'mf': [q.count(1), q.count(0)]} if q and ts['mode'] == 'xy' else {}),   # moduli dichiarati e ricostruiti
                  'gm': [[g['d'], g['st'], code(g['opp']), 1 if g['home'] else 0, g['gf'], g['ga'], (g['fx'][0] if g['fx'] else ('n.d.' if ts['mode'] == 'xy' else g['fr'])) or ''] for g in G]})
    T.sort(key=lambda t: t['n'])
    return {'c': f'C{end}', 'l': f'{y}-{str(end)[2:]}', 'live': live, 't': T, 'res': res}, CL


if __name__ == '__main__':
    ys = [int(a) for a in sys.argv[1:]] or list(range(1995, 2027))
    GP = build_roles(range(1995, 2027))
    core.WP = ld(H + '/wikipos.json') or {}
    os.makedirs(H + '/agg', exist_ok=True)
    for y in ys:
        s, cl = build(y, GP)
        json.dump({'s': s, 'cl': cl}, open(f'{H}/agg/s{y}.json', 'w'), ensure_ascii=False)
        print(y, len(s['t']), collections.Counter(t['mode'] for t in s['t']), collections.Counter(t['f'] for t in s['t']).most_common(4), flush=True)
