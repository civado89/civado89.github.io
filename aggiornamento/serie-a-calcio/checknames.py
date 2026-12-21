"""Controllo dei nomi ESPN con le rose delle voci it.wikipedia «<Club> AAAA-AAAA» (numero di maglia + nome).
ESPN a volte riassegna l'id di un vecchio giocatore a un altro (es. Cristian Molinaro diventato «Christian Molina», nato nel 1998):
se il nome ESPN non compare in rosa e il numero di maglia porta stabilmente a un altro giocatore, il nome giusto è quello
della rosa. Scrive name_fix.json {id: {'n': nome, 'it': voce}}."""
import sys, os, json, re, collections, unicodedata
import concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import careers, finish
H = finish.H
TPL = {'Verona': 'Hellas Verona', 'Chievo': 'ChievoVerona', 'SPAL': 'SPAL', 'Inter': 'Inter'}


def nrm(s): return re.sub(r'[^a-z ]', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()).split()


def club_article(team):
    for name in (TPL.get(team, team), team):
        t = careers.raw('it', 'Template:Calcio_' + name.replace(' ', '_')) or ''
        m = re.search(r'\|\s*voce\s*=\s*([^\n|}]+)', t) or re.search(r'\[\[([^\]|#:]+)\|', t)
        if m: return m.group(1).strip()
    return None


def roster(art, y):
    t = careers.raw('it', f'{art} {y}-{y + 1}'.replace(' ', '_')) or ''
    out = []
    for m in re.finditer(r'\{\{Calciatore in rosa([^{}]*(?:\{\{[^{}]*\}\}[^{}]*)*)\}\}', t, re.I):
        body = m.group(1)
        n = re.search(r'\|\s*n\s*=\s*\'*(\d+)', body)
        nm = re.search(r'\|\s*nome\s*=\s*\'*\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', body)
        if nm: out.append((n.group(1) if n else '', nm.group(2) or nm.group(1), nm.group(1)))
    return out


def same(a, b):
    A, B = set(nrm(a)), set(nrm(b))
    return bool(A & B) or any(x.startswith(z) or z.startswith(x) for x in A for z in B if len(x) >= 4 and len(z) >= 4)


def main():
    D = json.load(open(H + '/final.json'))['D']
    teams = sorted({t['n'] for s in D for t in s['t']})
    ART = {t: club_article(t) for t in teams}
    print('voci club mancanti:', [t for t, a in ART.items() if not a], flush=True)
    jobs = [(int(s['c'][1:]) - 1, t) for s in D for t in s['t'] if ART.get(t['n']) and int(s['c'][1:]) - 1 >= 2001]
    with cf.ThreadPoolExecutor(3) as ex:
        RO = list(ex.map(lambda j: roster(ART[j[1]['n']], j[0]), jobs))
    votes = collections.defaultdict(collections.Counter); seen = collections.defaultdict(int); nor = 0
    for (y, t), R in zip(jobs, RO):
        if not R: nor += 1; continue
        for p in t['p']:
            if not p[0].isdigit(): continue
            seen[p[0]] += 1
            if any(same(p[1], r[1]) for r in R): votes[p[0]]['ok'] += 1; continue
            byn = [r for r in R if p[6] and r[0] == str(p[6])]
            if len(byn) == 1: votes[p[0]][(byn[0][1], byn[0][2])] += 1
            else: votes[p[0]]['?'] += 1
    print(len(jobs), 'squadre-stagione,', nor, 'senza rosa su it.wiki', flush=True)
    # chi ha un'età impossibile (scheda ESPN di un altro) e in quali stagioni
    age = collections.defaultdict(set); lab = {}
    for s in D:
        y = int(s['c'][1:]) - 1
        for t in s['t']:
            for p in t['p']:
                lab.setdefault(p[0], p[1])
                if p[0].isdigit() and p[5] and (int(p[5]) > y - 15 or int(p[5]) < y - 45): age[p[0]].add(s['l'])
    F = json.load(open(H + '/final.json')); CAR = F['CAR']
    def car_has(pid, y, team):
        c = CAR.get(pid)
        if not c: return None
        l = f'{y}-{str(y + 1)[2:]}'
        return any(r[0] == l and finish.same_club(r[1], team) for r in c['r'])
    def first(n): return (nrm(n) or [''])[0]
    import difflib
    fix = {}
    # segnaposto ESPN: lo stesso id in più di 3 squadre nella stessa stagione
    teams_by = collections.defaultdict(lambda: collections.defaultdict(set))
    for s in D:
        for t in s['t']:
            for p in t['p']: teams_by[p[0]][s['l']].add(t['n'])
    for pid, d in teams_by.items():
        if max(len(v) for v in d.values()) > 3:
            fix[pid] = {'n': 'Giocatore non identificato', 'it': None, 'why': 'segnaposto ESPN', 'nodob': 1}
    def sur_sim(a, b):
        A, B = nrm(a), nrm(b)
        if not A or not B: return False
        if len(A) == 1: return A[0] in B
        x, z = A[-1], B[-1]
        return min(len(x), len(z)) >= 4 and (x.startswith(z[:min(len(z), 5)]) or z.startswith(x[:min(len(x), 5)]))
    def last_eq(a, b):
        A, B = nrm(a), nrm(b)
        return bool(A and B and A[-1] == B[-1])
    for pid in set(votes) | set(age):
        if pid in fix: continue
        c = votes.get(pid, collections.Counter())
        if pid in age:
            exact, fuzzy = collections.Counter(), collections.Counter()
            for (y, t), R in zip(jobs, RO):
                if not any(p[0] == pid for p in t['p']): continue
                for r in R:
                    if last_eq(lab[pid], r[1]): exact[(r[1], r[2])] += 1
                    elif sur_sim(lab[pid], r[1]): fuzzy[(r[1], r[2])] += 1
            if exact:   # nome giusto, data di nascita della scheda sbagliata
                fix[pid] = {'n': lab[pid], 'it': exact.most_common(1)[0][0][1], 'why': 'età (solo nascita)', 'nodob': 1}
            elif fuzzy:
                (n_, t_), _ = fuzzy.most_common(1)[0]
                fix[pid] = {'n': n_, 'it': t_, 'why': 'età', 'nodob': 1}
            else:
                fix[pid] = {'n': lab[pid], 'it': None, 'why': 'età (non trovato)', 'nodob': 1}
            continue
        best = [(k, v) for k, v in c.most_common() if k not in ('ok', '?')]
        if not best or c['ok']: continue
        (name, title), v = best[0]
        r_first = difflib.SequenceMatcher(None, first(lab[pid]), first(name)).ratio()
        r_full = difflib.SequenceMatcher(None, ' '.join(nrm(lab[pid])), ' '.join(nrm(name))).ratio()
        r_last = difflib.SequenceMatcher(None, (nrm(lab[pid]) or [''])[-1], (nrm(name) or [''])[-1]).ratio()
        if (r_first >= 0.75 and r_full >= 0.75) or (r_first >= 0.55 and r_last >= 0.6): continue   # stessa persona, solo traslitterazione o refuso
        if v >= 2: fix[pid] = {'n': name, 'it': title, 'why': f'rosa x{v}', 'nodob': 1}
    # segnaposto con molte presenze (sono portieri): il giocatore vero dal numero di maglia nella rosa di quella stagione
    for (y, t), R in zip(jobs, RO):
        for p in t['p']:
            if fix.get(p[0], {}).get('why') != 'segnaposto ESPN' or not (p[16] or p[7] > 8) or not p[6]: continue
            byn = [r for r in R if r[0] == str(p[6])]
            if len(byn) == 1: fix[f"{y}-{str(y + 1)[2:]}|{t['n']}|{p[0]}"] = {'n': byn[0][1], 'it': byn[0][2], 'why': 'segnaposto, numero di maglia'}
    json.dump(fix, open(H + '/name_fix.json', 'w'), ensure_ascii=False, indent=0)
    print(len(fix), 'nomi da correggere', flush=True)


if __name__ == '__main__':
    main()
