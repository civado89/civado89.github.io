#!/usr/bin/env python3
"""Completa voti_rt.json con i voti che WeTrakr non riporta, letti dalle pagine di rottentomatoes.com.

Uso: python3 rottentomatoes.py, dopo wetrakr.js; poi si rilancia costruisci.py.

WeTrakr spesso conosce la pagina di un titolo su Rotten Tomatoes ma non il voto, anche per titoli molto recensiti. Qui si aprono solo
le pagine di film e serie ancora senza voto della critica. L'indirizzo viene da WeTrakr o, se manca, da Wikidata (proprietà P1258)
con il codice IMDb: mai da una ricerca per titolo, che confonderebbe gli omonimi. Chi resta senza voto si riprova dopo GIORNI.
"""
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

QUI = Path(__file__).resolve().parent
VOTI = QUI / 'voti_rt.json'
SITO = 'https://www.rottentomatoes.com/'
GIORNI = 28
INSIEME = 3
OGGI = date.today().isoformat()


def scarica(indirizzo):
    """None se la pagina non esiste."""
    richiesta = urllib.request.Request(indirizzo, headers={'User-Agent': 'Mozilla/5.0', 'Accept': '*/*'})
    for attesa in (5, 20, 0):
        try:
            with urllib.request.urlopen(richiesta, timeout=60) as r:
                return r.read().decode('utf-8')
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if not attesa:
                raise
        except OSError:
            if not attesa:
                raise
        time.sleep(attesa)


def da_wikidata(codici):
    """Codice IMDb -> pagina su Rotten Tomatoes ('m/...' o 'tv/...')."""
    trovati = {}
    for i in range(0, len(codici), 150):
        valori = ' '.join(f'"{c}"' for c in codici[i:i + 150])
        domanda = f'SELECT ?imdb ?rt WHERE {{ VALUES ?imdb {{ {valori} }} ?x wdt:P345 ?imdb; wdt:P1258 ?rt. }}'
        risposta = json.loads(scarica('https://query.wikidata.org/sparql?format=json&query=' + urllib.parse.quote(domanda)))
        for r in risposta['results']['bindings']:
            if re.fullmatch(r'(m|tv)/[^/]+', r['rt']['value']):  # non le singole stagioni
                trovati[r['imdb']['value']] = r['rt']['value']
    return trovati


def leggi(via):
    testo = scarica(SITO + via)
    time.sleep(0.5)
    if testo is None:
        return None
    voti = {}
    for nome, campo in (('criticsScore', 'c'), ('audienceScore', 'p')):
        for blocco in re.findall(rf'"{nome}":(\{{[^{{}}]*\}})', testo):  # il primo è quello del titolo, gli altri di titoli consigliati
            dati = json.loads(blocco)
            if 'title' not in dati:
                continue
            if dati.get('scorePercent'):
                voti[campo] = int(dati['scorePercent'].rstrip('%'))
                if campo == 'c':
                    voti['nc'] = dati['reviewCount']
            break
    return voti


def main():
    voti = json.loads(VOTI.read_text(encoding='utf-8'))
    dati = json.loads((QUI.parents[1] / 'database/dati.js').read_text(encoding='utf-8').removeprefix('window.DATA=').strip().removesuffix(';'))
    limite = (date.today() - timedelta(days=GIORNI)).isoformat()
    vie = {}
    for s in dati['sezioni']:
        for v in s['voci'] if s['id'] in ('film', 'serie') else []:
            m = re.search(r'(tt\d+|(?:movie|tv)/\d+)', v['u'])
            x = m and voti.get(m[1])
            if x and 'c' not in x and x.get('rt', '') < limite:
                vie[m[1]] = x.get('u') and ('m/' if s['id'] == 'film' else 'tv/') + x['u'].split('/')[-1]
    vie.update(da_wikidata([c for c, via in vie.items() if not via and c.startswith('tt')]))
    falliti = []

    def completa(codice):
        try:
            letti = leggi(vie[codice])
        except (OSError, ValueError, KeyError) as e:
            falliti.append(f'{codice} {vie[codice]} {e}')
            return
        voti[codice].update(letti or {}, rt=OGGI, **({'u': vie[codice].split('/')[1]} if letti is not None else {}))

    da_leggere = [c for c, via in vie.items() if via]
    with ThreadPoolExecutor(INSIEME) as gruppo:
        list(gruppo.map(completa, da_leggere))
    righe = ',\n'.join(f'{json.dumps(c)}: {json.dumps(voti[c], ensure_ascii=False, separators=(",", ":"))}' for c in sorted(voti))
    VOTI.write_text('{\n' + righe + '\n}\n', encoding='utf-8')
    print(f'{len(vie)} titoli senza voto, {len(da_leggere)} con una pagina, {sum("c" in voti[c] for c in da_leggere)} voti trovati')
    print('falliti:', falliti)


if __name__ == '__main__':
    main()
