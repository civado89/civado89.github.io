"""Vincitori dei premi del cinema -> r_cinema.json. Le pagine da leggere sono in pagine_cinema.txt, una per riga:

premio|lettore|lingua|pagina di Wikipedia|categoria|opzioni
I lettori (F, L, M, E, K, T, C, X, A, P) sono funzioni di cinema.py; le opzioni sono i loro argomenti.
Uso: python giro_cinema.py [sigle dei premi]
"""
import json, re, sys
from multiprocessing import Pool

import cinema, lib
from cinema_fix import sistema
from scarica import CART, QUI

PIU_VINCITORI = re.compile('carriera|speciale|tecnico|giovanile|onorari|dieci|cinque')


def uno(riga):
    """Righe lette da una pagina e avvisi, senza mai fermare il giro."""
    lib.R.clear(); cinema.LOG.clear(); cinema.ANNITXT.clear()
    p, f, lingua, pagina, cat = riga[:5]
    k = eval(f'dict({riga[5] if len(riga) > 5 else ""})', vars(cinema))
    if cat == 'Miglior film':
        k.setdefault('m', 1)
    if f == 'F' and PIU_VINCITORI.search(cat):
        k.setdefault('piu_', True)
    if f not in 'FLTCA':
        k.pop('m', None)
    try:
        getattr(cinema, f)(p, lingua, pagina, *([cat] if f in 'FLTCA' else []), **k)
        if f == 'F' and not lib.R:  # niente tabella: si prova a leggere un elenco
            for z in ('win', 'col', 'sel', 'piu_', 'orig'):
                k.pop(z, None)
            avvisi = list(cinema.LOG); cinema.LOG.clear()
            cinema.L(p, lingua, pagina, cat, **k)
            if not lib.R:
                cinema.LOG[:] = avvisi
    except FileNotFoundError:
        return [], [f'NON SCARICATA {lingua}:{pagina} ({p})']
    except Exception as e:
        return [], [f'GUASTO {p}, {lingua}:{pagina}: {type(e).__name__} {str(e)[:120]}']
    return list(lib.R), list(cinema.LOG)


def main(sigle):
    righe = [x.rstrip('\n').split('|', 5) for x in open(QUI + 'pagine_cinema.txt', encoding='utf-8') if x.strip() and x[0] != '#']
    with Pool(4) as pool:
        esiti = pool.map(uno, [r for r in righe if not sigle or r[0] in sigle], chunksize=2)
    out = sistema([r for a, _ in esiti for r in a])
    for r in out:
        r['a'] = 'c'
    json.dump(out, open(CART + 'r_cinema.json', 'w'), ensure_ascii=False)
    for avviso in (x for _, b in esiti for x in b):
        print(avviso[:200])
    print(len(out), 'righe')


if __name__ == '__main__':
    main(set(sys.argv[1:]))
