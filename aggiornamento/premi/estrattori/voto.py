"""Chi vota: 0 premi del pubblico, 1 premi di una giuria, 2 premi misti.

Pubblico: voto aperto di lettori, giocatori, spettatori, studenti, soci di associazioni di appassionati.
Giuria: giurie, critici, accademie, associazioni di categoria, redazioni.
Misti: lo stesso premio dipende dagli uni e dagli altri, per esempio cinquina della giuria e voto finale dei lettori.
Vale il premio; le singole categorie che fanno eccezione (il premio del pubblico di un festival) si riconoscono dal nome.
"""
import re

MISTI = set('''strega campiello grinzane acqui estense comisso stresa racalmare bergamo chiara galileo irishbook theakston smarties
 ignatz ringo mangataisho japanexpo dirks fnac ennie csr double6 trictrac famitsu tga vga sxsw canadian
 bluedragon filmfare spirit saturn naacp ciak'''.split())
# premi del pubblico o misti con sezioni affidate a una giuria
GIURIA_IN_PUBBLICO = {
    'toronto': re.compile(r'^(?!Premio del pubblico)'),
    'sxsw_c': re.compile(r'^Gran premio'),
    'joystick': re.compile(r"critics|developers|editor|streamers|outstanding contribution|lifetime|breakthrough|hall of fame", re.I),
    'ringo': re.compile(r'Mike Wieringo'),
}
VOTO = re.compile(r"""del\ pubblico|dal\ pubblico|del\ pubblico\ giovane|(?:de|da)gli\ studenti|dello\ spettatore|premio\ dei\ lettori|mondello\ giovani|poesia\ giovani
 |publikum|prix\ du\ public|prix\ des\ lecteurs|votaci[oó]n\ popular|graczy|atomium.*enfants|\bpiù\ amat[oa]\b
 |audience\ award|readers?['’]?s?\ award|people['’]?s?\ choice|voters\ choice|popular\ award|viewer['’]?s\ choice|listeners['’]\ choice
 |fan['’]?s?['’]?\ (?:favou?rite|choice|award)|gamer['’]?s?['’]?\ choice|gamers['’]?\ award|player['’]?s?['’]?\ (?:choice|voice)|denmark's\ favou?rite""",re.I | re.X)


def voto(p, categoria, anno, chi_decide):
    """p = sigla del premio, chi_decide = voce della scheda (3 professionisti, 2 giuria, 1 pubblico, 0 redazione)."""
    if p in GIURIA_IN_PUBBLICO and GIURIA_IN_PUBBLICO[p].search(categoria):
        return 1
    if VOTO.search(categoria) or p == 'brancati' and categoria == 'Giovani':
        return 0
    if p == 'lux' and anno >= 2021:  # dal 2021 metà del voto è del pubblico europeo, prima solo dei deputati
        return 2
    return base(p, chi_decide)


def base(p, chi_decide):
    return 2 if p in MISTI else 0 if chi_decide == 1 else 1
