"""Allenatori di ogni squadra per giornata dalla voce di it.wikipedia "Serie A AAAA-AAAA" (tabella Allenatori)."""
import re, json, os, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import careers


def nrm(s):
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()).split())


def link_text(s):
    s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    return ' '.join(re.sub(r'<[^>]+>', '', s).split()).strip(' ,;')


def season_coaches(y):
    """{nome squadra wiki: [[allenatore, da_giornata, a_giornata], ...]}"""
    title = f'Serie_A_{y}-{y + 1}'
    t = careers.raw('it', title) or ''
    t = re.sub(r'<ref[^>]*/>|<ref.*?</ref>', '', t, flags=re.S)
    m = re.search(r'\n==+\s*Allenatori[^=\n]*==+\s*\n(.*?)\n\|\}', t, re.S)
    if not m: return {}
    tab = m.group(1)
    out = {}
    for row in tab.split('\n|-')[1:]:
        cells = [c.strip() for c in re.split(r'\n\|\s?|\|\|', '\n' + row.strip()) if c.strip() and not c.strip().startswith('!')]
        if len(cells) < 2: continue
        team = link_text(re.sub(r'\{\{Calcio ([^|}]+)[^}]*\}\}', r'\1', cells[0]))
        team = re.sub(r'^\s*(align|style)=[^|]*\|', '', team).strip()
        L = []
        for part in re.split(r'<br\s*/?>', cells[1]):
            nm = link_text(re.sub(r'<small>.*?</small>|\(.*?\)', '', part))
            if not nm: continue
            rg = re.search(r'(\d+)\s*ª?\s*[-–]\s*(\d+)\s*ª?', part)
            one = re.search(r'\((\d+)\s*ª\)', part)
            opn = re.search(r'(\d+)\s*ª?\s*[-–]', part)
            a, b = (int(rg.group(1)), int(rg.group(2))) if rg else ((int(one.group(1)),) * 2 if one else (int(opn.group(1)), 99) if opn else (1, 99))
            L.append([nm, a, b])
        if L: out[team] = L
    return out


def match_team(wiki, name):
    """trova la riga wiki della squadra (nome ESPN tradotto)."""
    n = nrm(name)
    for k in wiki:
        if nrm(k) == n: return k
    for k in wiki:
        a, b = nrm(k), n
        if a and b and (a in b or b in a): return k
    return None


if __name__ == '__main__':
    for y in [int(a) for a in sys.argv[1:]]:
        print(y, json.dumps(season_coaches(y), ensure_ascii=False)[:1500])
