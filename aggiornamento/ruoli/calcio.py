"""Reparto dei calciatori (P/D/C/A) letto dalle voci Wikipedia, per correggere quello delle fonti di gara.

ESPN e UEFA danno a volte un reparto sbagliato per tutta una stagione (Perrotta attaccante, Hübner
centrocampista). La voce Wikipedia lo corregge SOLO quando lo esclude: esterni bassi, mediani, trequartisti
e ali sono compatibili con due reparti, e lì resta quello della distinta.
"""
import re

# parola nella voce -> reparti compatibili; il primo è quello da usare se la distinta è incompatibile
PAROLE = [
    (r'goal ?keeper|portiere', 'P'),
    (r'wing[ -]?back|full[ -]?back|(?:left|right)[ -]back|terzino|esterno sinistro basso|fluidificante|utility', 'DC'),
    (r'cent(?:re|er|ral)[ -]?(?:back|half|defender)|stopper|sweeper|libero|difensore centrale', 'D'),
    (r'defensive midfield|holding midfield|mediano|\bdefender|\bdifensore', 'DC*'),
    (r'(?:second|support(?:ing)?) striker|seconda punta|attacking midfield|trequartista|winger|wide midfield|(?:left|right) (?:wing|midfield)|\bala\b|esterno offensivo|fantasista', 'CA*'),
    (r'midfield|centrocampista|regista|mezzala|playmaker', 'C'),
    (r'striker|cent(?:re|er)[ -]?forward|centravanti|\bforward|attaccante|\bpunta', 'A')]


def reparti(s):
    """Testo del ruolo -> lettere compatibili, in ordine ('' se non si capisce)."""
    s = (s or '').lower(); trovati = []
    for exp, l in PAROLE:
        for m in list(re.finditer(exp, s)):
            trovati.append((m.start(), exp, l)); s = s[:m.start()] + ' ' * (m.end() - m.start()) + s[m.end():]
    out = ''
    for _, exp, l in sorted(trovati):
        l = l.rstrip('*')
        out += ''.join(c for c in l if c not in out)
    return out


def campo(t):
    """Campo ruolo dell'infobox (en o it) come testo semplice."""
    m = re.search(r'\|\s*(?:position|Ruolo)\s*=[ \t]*((?:(?!\n\s*[|}]).)*)', t or '', re.S | re.I)
    if not m: return ''
    s = re.sub(r'<ref.*?(?:/>|</ref>)|<!--.*?-->', ' ', m.group(1), flags=re.S)
    s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', s)
    return re.sub(r'\s+', ' ', re.sub(r'<.*?>|[{}*|]', ' ', s)).strip()


def correggi(lettera, voce):
    """Reparto da usare: quello della distinta se la voce lo ammette, altrimenti quello della voce."""
    r = reparti(voce)
    if not r or lettera in r: return lettera
    return r[0]
