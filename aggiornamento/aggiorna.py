"""Aggiorna le stagioni in corso degli archivi. Uso: python aggiornamento/aggiorna.py [euroleague serie-a nba champions serie-a-calcio muse]

Ogni archivio gira per conto suo: se uno fallisce (sito irraggiungibile, IP bloccato) gli altri
vanno avanti e la sua pagina resta com'era. Esce con errore se almeno uno è fallito.
"""
import sys, os, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
TUTTI = ['euroleague', 'serie-a', 'nba', 'champions', 'serie-a-calcio', 'muse']

def main():
    scelti = [a for a in (sys.argv[1:] or TUTTI)]
    falliti = []
    for a in scelti:
        if a not in TUTTI: print('archivio sconosciuto:', a); falliti.append(a); continue
        print(f'\n===== {a} =====', flush=True); t0 = time.time()
        r = subprocess.run([sys.executable, os.path.join(HERE, a, 'aggiorna.py')])
        print(f'===== {a}: {"ok" if r.returncode == 0 else "FALLITO"} in {round(time.time() - t0)} s', flush=True)
        if r.returncode: falliti.append(a)
    if falliti:
        print('Falliti:', ', '.join(falliti)); sys.exit(1)

if __name__ == '__main__':
    main()
