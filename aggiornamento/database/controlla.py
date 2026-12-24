#!/usr/bin/env python3
"""Confronta database/dati.js appena rigenerato con la versione già pubblicata e dice se si può pubblicare.

Uso: python3 controlla.py [versione], di solito origin/main (il valore predefinito).

Esce con errore, e allora NON si pubblica, se cambia l'elenco delle sezioni, se compare un campo inatteso, un indirizzo email
o una lista privata, o se una sezione perde più di un decimo delle voci o dei voti: di solito vuol dire che una fonte è stata letta a metà.
Stampa sempre voci e liste nuove, da leggere prima di pubblicare.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from costruisci import CAMPI, FILTRI, LISTE_PRIVATE

RADICE = Path(__file__).resolve().parents[2]
EMAIL = re.compile(r'[\w.+-]+@[\w-]+(\.[\w-]+)+')  # nei podcast può esserci: qualche produttore lo usa come nome


def leggi(testo):
    return {s['id']: s for s in json.loads(testo.removeprefix('window.DATA=').strip().removesuffix(';'))['sezioni']}


def liste(sezione):
    return {x for v in sezione['voci'] for x in v.get('l', [])}


def main():
    versione = sys.argv[1] if len(sys.argv) > 1 else 'origin/main'
    prima = leggi(subprocess.run(['git', 'show', f'{versione}:database/dati.js'], cwd=RADICE, check=True, capture_output=True, text=True).stdout)
    ora = leggi((RADICE / 'database/dati.js').read_text(encoding='utf-8'))
    errori = []
    if set(ora) != set(FILTRI):
        errori.append(f'sezioni diverse da quelle previste: {sorted(set(ora) ^ set(FILTRI))}')
    for ident, s in ora.items():
        for v in s['voci']:
            if set(v) - set(CAMPI):
                errori.append(f'{ident}: campi inattesi {sorted(set(v) - set(CAMPI))} in {v["t"]}')
            if ident != 'podcast' and EMAIL.search(json.dumps(v, ensure_ascii=False)):
                errori.append(f'{ident}: indirizzo email in {v["t"]}')
        if any(LISTE_PRIVATE.search(x) for x in liste(s)):
            errori.append(f'{ident}: una lista privata')
        vecchia = prima.get(ident, {'voci': []})
        n, m, chiave = len(vecchia['voci']), len(s['voci']), lambda v: (v['t'], v.get('u'))
        if m < n * 0.9 - 1:
            errori.append(f'{ident}: da {n} a {m} voci')
        votate, prima_votate = (sum('v' in v for v in x['voci']) for x in (s, vecchia))
        if votate < prima_votate * 0.9 - 1:
            errori.append(f'{ident}: da {prima_votate} a {votate} voti')
        gia, adesso = {chiave(v) for v in vecchia['voci']}, {chiave(v) for v in s['voci']}
        print(f'{ident}: da {n} a {m} voci, {len(adesso - gia)} nuove, {len(gia - adesso)} tolte' + (f', {votate} con voto' if votate else ''))
        if n:
            print(''.join(f'  + {t}\n' for t, _ in sorted(adesso - gia, key=str)), end='')
            for x in sorted(liste(s) - liste(vecchia)):
                print('  lista nuova:', x)
    print('\n'.join(['NON PUBBLICARE'] + errori) if errori else 'Si può pubblicare.')
    sys.exit(bool(errori))


if __name__ == '__main__':
    main()
