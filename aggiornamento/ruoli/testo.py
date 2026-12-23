"""Legge il ruolo di un cestista dal testo di una voce Wikipedia (infobox en/it/es/fr).

Restituisce i ruoli dichiarati, nell'ordine della voce, come numeri: 1=PG 2=SG 3=SF 4=PF 5=C
(1.5 = guardia generica, 2.5 = guardia-ala, 3.5 = ala generica, 4.5 = ala-centro).
"""
import re

CAMPI = {'en': r'(?:career_|player_)?positions?', 'it': r'Ruolo', 'es': r'posici[oó]n', 'fr': r'(?:position|poste)[^=\n]*'}
# l'ordine conta: prima le forme specifiche, poi quelle generiche
PAROLE = [
    (r'point[ -]?guard|playmaker|\bplay\b|\bPG\b|\bbase\b|meneur', 1), (r'combo[ -]?guard|play[ -/]guardia', 1.5),
    (r'shooting[ -]?guard|guardia tiratrice|\bSG\b|escolta|arri[eè]re', 2), (r'swingman|guard[ -]?forward|guardia[ -/]ala|ala[ -/]guardia|arri[eè]re[ -]ailier', 2.5),
    (r'small[ -]?forward|ala piccola|\bSF\b|\bailier\b(?! fort)|\balero\b', 3), (r'power[ -]?forward|stretch four|ala grande|ala forte|\bPF\b|ala-p[ií]vot|ailier fort', 4),
    (r'forward[ -/]cent(?:er|re)|cent(?:er|re)[ -/]forward|ala[ -/]centro|ala[ -/]pivot', 4.5),
    (r'\bcent(?:er|re|ro)\b|\bpivot\b|\bp[ií]vot\b', 5), (r'\bguard(?:ia)?\b', 1.5), (r'\bforward\b|\bala\b', 3.5)]
SPEC = re.compile('|'.join(f'(?P<k{i}>{p})' for i, (p, _) in enumerate(PAROLE)), re.I)


def _estrai(s, lingua):
    s = re.sub(r'<ref.*?(?:/>|</ref>)|<!--.*?-->', ' ', s, flags=re.S)
    s = re.sub(r'\[\[([^\]|]*)\|[^\]]*\]\]', r'\1', s)
    s = re.sub(r'\((?:basketball|pallacanestro|baloncesto|basket-ball|basket)[^)]*\)', ' ', s, flags=re.I)
    out = []
    for x in SPEC.finditer(s):
        v = PAROLE[int(x.lastgroup[1:])][1]
        if v not in out: out.append(v)
    spec = [v for v in out if v == int(v)]
    return spec or out   # una dicitura generica accanto a una specifica non aggiunge nulla


def ruoli_da_testo(t, lingua):
    t = t or ''
    for m in re.finditer(r'\|\s*' + CAMPI[lingua] + r'\s*=[ \t]*((?:(?!\n\s*[|}]).)*)', t, re.S | re.I):
        r = _estrai(m.group(1), lingua)
        if r: return r
    # senza campo: la prima frase in cui la voce dice in che ruolo gioca
    if lingua != 'en': return []
    corpo = re.sub(r'\n\s*\|[^\n]*', '', t[:14000])
    for m in re.finditer(r'(?:plays?|played|playing) (?:at |as |in |mainly |primarily |both |either )*(?:the |a |an )?([^.\n]{0,120}?(?:guard|forward|center|centre|swingman)[^.\n]{0,60})|(?:cm|in|\))[^.\n]{0,20} tall (?:\[*)?([^.\n]{0,80}(?:guard|forward|center|centre|swingman)[^.\n]{0,40})', corpo, re.I):
        r = _estrai(m.group(1) or m.group(2), lingua)
        if r: return r
    return []


def valore(r):
    """Ruoli in ordine -> un solo numero: il primo pesa di più."""
    if not r: return None
    if len(r) == 1: return float(r[0])
    resto = sum(r[1:]) / (len(r) - 1)
    return round(0.62 * r[0] + 0.38 * resto, 2)
