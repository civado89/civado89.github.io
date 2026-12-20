"""Aggiorna la stagione NBA in corso in nba-archivio/index.html.

Fonte: basketball-reference.com, una pagina ogni ~4 secondi (limite del sito: oltre 20 richieste
al minuto blocca l'IP per un'ora). Per una stagione servono circa 65 pagine, quindi ~5 minuti.
Anno = anno di FINE stagione (2027 = 2026-27).
"""
import sys, os, re, json, time, datetime, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from comune import Pagina, dl, oggi, sostituisci_stagione

R = dl('nba', 'raw')

class Bloccato(Exception):
    pass

def get(u):
    f = R + '/' + u.replace('/', '_')
    if os.path.exists(f) and os.path.getsize(f) > 20000: return open(f, errors='replace').read()
    for k in range(4):
        r = subprocess.run(['curl', '-s', '-A', 'Mozilla/5.0 (X11; Linux x86_64)', '-o', f, '-w', '%{http_code}', 'https://www.basketball-reference.com/' + u], capture_output=True, text=True)
        time.sleep(3.6)
        if r.stdout == '200': return open(f, errors='replace').read()
        print('ERR', u, r.stdout, flush=True)
        if r.stdout in ('429', '403'): raise Bloccato(f'basketball-reference ha risposto {r.stdout} su {u}')
        if r.stdout == '404':
            if os.path.exists(f): os.remove(f)
            return ''
        time.sleep(10)
    raise Bloccato(f'basketball-reference non risponde su {u}')

def fetch(y):
    s = get(f'leagues/NBA_{y}.html')
    teams = sorted(set(re.findall(rf'/teams/([A-Z]{{3}})/{y}\.html', s)))
    print(y, len(teams), 'squadre', flush=True)
    for tc in teams:
        get(f'teams/{tc}/{y}.html'); get(f'teams/{tc}/{y}_start.html')
    get(f'playoffs/NBA_{y}.html')
    get(f'leagues/NBA_{y}_transactions.html')
    return teams

def playin(y):
    """Play-in da Wikipedia (non è su basketball-reference), stessa logica di playin.py."""
    title = f'{y-1}–{str(y)[2:]}_NBA_season'
    r = subprocess.run(['curl', '-s', '-m', '40', f'https://en.wikipedia.org/w/index.php?title={title}&action=raw'], capture_output=True, text=True)
    t = r.stdout
    def clean(s):
        m = re.search(r'\[\[[^|\]]*?(?:\d{4}–\d{2} )?([^|\]]*?) season\|([^\]]*)\]\]', s)
        if m: return m.group(1).strip(), m.group(2).strip()
        return None, re.sub(r"'''?|''", '', s).strip()
    G = []
    for conf, lab in (('Eastern', 'Est'), ('Western', 'Ovest')):
        i = t.find(f'section={conf} Conference Play-in')
        if i < 0: return None
        sec = t[i:t.find('}}</onlyinclude>', i)]; F = {}
        def g(rd, k):
            tm = re.search(rf'\|\s*RD{rd}-team{k}\s*=(.*)', sec).group(1); sc = re.search(rf'\|\s*RD{rd}-score{k}\s*=(.*)', sec).group(1)
            full, short = clean(tm)
            if full: F[short] = full
            return F.get(short, short), int(re.sub(r'\D', '', sc))
        try:
            a = g(1, 1); b = g(1, 2); G.append([f'{lab} · 7ª-8ª', a[0], a[1], b[0], b[1]])
            a = g(1, 3); b = g(1, 4); G.append([f'{lab} · 9ª-10ª', a[0], a[1], b[0], b[1]])
            a = g(2, 1); b = g(2, 2); G.append([f"{lab} · spareggio per l'8ª", a[0], a[1], b[0], b[1]])
        except (AttributeError, ValueError):
            return None
    return G

def draft(y):
    """Scelte del draft dell'anno y (per le matricole della stagione)."""
    import nagg
    out = {}
    sp = nagg.soup(get(f'draft/NBA_{y}.html')); t = sp.find('table', id='stats')
    if not t: return out
    rnd = 1
    for tr in t.find_all('tr'):
        m = re.search(r'Round (\d+)', tr.get_text())
        if m and not tr.find('td'): rnd = int(m.group(1)); continue
        a = tr.find('td', attrs={'data-stat': 'player'}); pk = tr.find('td', attrs={'data-stat': 'pick_overall'})
        if not a or not pk: continue
        pid = a.get('data-append-csv') or (a.find('a')['href'].split('/')[-1][:-5] if a.find('a') else None)
        tm = tr.find('td', attrs={'data-stat': 'team_id'})
        if pid and pid not in out: out[pid] = [y, rnd, int(pk.get_text() or 0), tm.get_text(strip=True) if tm else '']
    return out

def main():
    pg = Pagina('nba-archivio')
    D = pg.get('let DATA='); C = pg.get('const CLUB='); DR = pg.get('DRAFT=')
    t = datetime.date.today(); y0 = t.year + 1 if t.month >= 8 else t.year
    years = sorted({int(s['c'][1:]) for s in D if s.get('live')} | {y0})
    print('NBA: stagioni da aggiornare', years, flush=True)
    done = []
    for y in years:
        if not fetch(y): print(y, 'stagione non ancora iniziata: salto'); continue
        if t.month >= 4:
            pi = playin(y)
            if pi:
                f = os.path.join(dl('nba'), 'playin_names.json')
                W = json.load(open(f)) if os.path.exists(f) else {}
                W[str(y)] = pi; json.dump(W, open(f, 'w'), ensure_ascii=False)
        done.append(y)
    if not done: return
    import nagg
    DA = json.load(open(os.path.join(HERE, 'draft.json')))
    for y in done:
        if str(y - 1) not in {str(v[0]) for v in DA.values()}: DA.update({k: v for k, v in draft(y - 1).items() if k not in DA})
    HN = {'SEA': 'Seattle SuperSonics', 'NJN': 'New Jersey Nets', 'VAN': 'Vancouver Grizzlies', 'NOH': 'New Orleans Hornets', 'NOK': 'New Orleans/Oklahoma City Hornets', 'CHA': 'Charlotte Bobcats', 'CHH': 'Charlotte Hornets', 'KCK': 'Kansas City Kings', 'SDC': 'San Diego Clippers', 'NOJ': 'New Orleans Jazz', 'WSB': 'Washington Bullets', 'BUF': 'Buffalo Braves'}
    for y in done:
        s = nagg.season(y)
        if not any(t_['w'] + t_['l'] for t_ in s['t']): print(s['c'], 'nessuna gara giocata: salto'); continue
        for t_ in s['t']:
            logo = t_.pop('_logo', None)
            C[t_['c']] = {'n': t_['n'], 'cr': logo or (C.get(t_['c']) or {}).get('cr')}
            for p in t_['p']:
                v = DA.get(p[0])
                if v and p[0] not in DR: DR[p[0]] = [v[0], v[1], v[2], HN.get(v[3]) or (C.get(v[3]) or {}).get('n') or v[3]]
        print(s['c'], sostituisci_stagione(D, s), len(s['t']), 'squadre', 'in corso' if s['live'] else 'chiusa', flush=True)
    pg.set('let DATA=', D); pg.set('const CLUB=', C); pg.set('DRAFT=', DR); pg.set('const GEN=', oggi()); pg.save()

if __name__ == '__main__':
    main()
