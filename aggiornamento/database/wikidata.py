#!/usr/bin/env python3
"""Completa da Wikidata registi e ideatori mancanti nel canale "Il database di Stefano".

Uso: python3 wikidata.py database.html

Chiede solo i codici IMDb di film e serie che non sono ancora in wikidata.json e aggiorna quel file, che
costruisci.py legge. Un codice senza risposta resta nel file con le liste vuote, così non viene richiesto ogni volta:
per riprovare, basta togliere quelle righe.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from costruisci import leggi_database

ARCHIVIO = Path(__file__).with_name('wikidata.json')
BLOCCO = 120
# autore: regista per i film, ideatore per le serie; paese: solo come riserva, quando il database non lo ha
PROPRIETA = {'film': ('P57',), 'serie': ('P170', 'P57')}


def interroga(codici, proprieta):
    valori = ' '.join(f'"{c}"' for c in codici)
    query = ('SELECT ?c ?vLabel WHERE { VALUES ?c { %s } ?o wdt:P345 ?c; wdt:%s ?v. '
             'SERVICE wikibase:label { bd:serviceParam wikibase:language "it,en,mul,fr,es,de". } }' % (valori, proprieta))
    corpo = urllib.parse.urlencode({'query': query, 'format': 'json'}).encode()
    richiesta = urllib.request.Request('https://query.wikidata.org/sparql', corpo, {'User-Agent': 'stanza-catalogo/1.0'})
    for attesa in (5, 20, 60, None):
        try:
            with urllib.request.urlopen(richiesta, timeout=70) as r:
                righe = json.load(r)['results']['bindings']
            break
        except (urllib.error.URLError, TimeoutError):
            if attesa is None:
                raise
            time.sleep(attesa)
    trovati = {}
    for r in righe:
        nome = r['vLabel']['value']
        if not re.fullmatch(r'Q\d+', nome) and nome not in trovati.setdefault(r['c']['value'], []):
            trovati[r['c']['value']].append(nome)
    return trovati


def main():
    archivio = json.loads(ARCHIVIO.read_text(encoding='utf-8')) if ARCHIVIO.exists() else {}
    for sezione in leggi_database(sys.argv[1])['sezioni']:
        if sezione['id'] not in PROPRIETA:
            continue
        film = sezione['id'] == 'film'
        codici = {}
        for v in sezione['voci']:
            m = re.search(r'/title/(tt\d+)', v.get('u') or '')
            if m and m[1] not in archivio:
                codici[m[1]] = v
        for campo, proprieta, chiedi in (
                ('a', PROPRIETA[sezione['id']], [c for c, v in codici.items() if not film or not v.get('s')]),
                ('p', ('P495',), [c for c, v in codici.items() if not v.get('g2')])):
            for p in proprieta:
                chiedi = [c for c in chiedi if not archivio.get(c, {}).get(campo)]
                for i in range(0, len(chiedi), BLOCCO):
                    trovati = interroga(chiedi[i:i + BLOCCO], p)
                    for c in chiedi[i:i + BLOCCO]:
                        archivio.setdefault(c, {})[campo] = trovati.get(c, [])
                print(sezione['id'], campo, p, len(chiedi), 'chiesti,', sum(bool(archivio[c][campo]) for c in chiedi), 'trovati')
    righe = ',\n'.join(json.dumps(c) + ': ' + json.dumps(archivio[c], ensure_ascii=False) for c in sorted(archivio))
    ARCHIVIO.write_text('{\n' + righe + '\n}\n', encoding='utf-8')


if __name__ == '__main__':
    main()
