#!/usr/bin/env python3
"""Costruisce database/dati.js, i dati del canale "Il database di Stefano".

Uso: python3 costruisci.py database.html spotify.json esclusi.txt

- database.html: il database personale completo, che sta solo sul computer di Stefano e NON va nel repo.
- spotify.json: la libreria Spotify, lista di [uri senza "spotify:", titolo, sottotitolo] in ordine di libreria.
- esclusi.txt: titoli da lasciare fuori dal sito, uno per riga. Nemmeno questo va nel repo.

Il sito e pubblico: escono solo le sezioni elencate in SEZIONI, il resto del database non viene mai scritto.
"""
import json
import re
import sys
from pathlib import Path

SEZIONI = ['film', 'serie', 'libri', 'giochi', 'videogiochi']  # piu musica e podcast, da Spotify
LISTE_PRIVATE = re.compile(r'famiglia', re.I)
PLAYLIST_PERSONALIZZATE = {'Release Radar', 'Discover Weekly', 'I tuoi brani più ascoltati'}  # cambiano per chi le apre
NOTE = {
    'film': 'Da WeTrakr: film visti e liste personali.',
    'serie': 'Da WeTrakr: stato di visione e liste personali.',
    'libri': 'Da Goodreads: scaffali come liste, genere e formato come filtri.',
    'giochi': 'Da BoardGameGeek: collezione e lista dei desideri.',
    'videogiochi': 'Da GameTrack: libreria e lista dei desideri.',
}
PAESI = {'AF': 'Afghanistan', 'BA': 'Bosnia ed Erzegovina', 'CL': 'Cile', 'DZ': 'Algeria', 'EE': 'Estonia', 'HR': 'Croazia',
         'IS': 'Islanda', 'JO': 'Giordania', 'LB': 'Libano', 'LU': 'Lussemburgo', 'LV': 'Lettonia', 'MA': 'Marocco',
         'MK': 'Macedonia del Nord', 'PH': 'Filippine', 'PS': 'Palestina', 'QA': 'Qatar', 'RS': 'Serbia', 'SG': 'Singapore',
         'SI': 'Slovenia', 'TH': 'Thailandia', 'VE': 'Venezuela', 'ZA': 'Sudafrica'}
CAMPI = ('t', 's', 'y', 'l', 'g', 'g2', 'e', 'd', 'dl', 'n', 'u')


def pulisci(voce):
    return {k: voce[k] for k in CAMPI if voce.get(k)}


def leggi_database(percorso):
    testo = Path(percorso).read_text(encoding='utf-8')
    return json.JSONDecoder().raw_decode(testo[testo.index('const DATA=') + 11:])[0]


def dal_database(dati):
    tutte = {s['id']: s for s in dati['sezioni']}
    for nome in SEZIONI:
        s = tutte[nome]
        voci = []
        for v in s['voci']:
            v = dict(v, l=[x for x in v['l'] if not LISTE_PRIVATE.search(x)])
            v['g2'] = [PAESI.get(x, x) for x in v.get('g2') or []]
            # le date di visione dei film e quelle "in lista" sono date di uscita o di importazione, non reali
            if nome in ('film', 'videogiochi') or v.get('dl') == 'in lista':
                v['d'] = v['dl'] = ''
            voci.append(pulisci(v))
        yield {'id': nome, 'nome': s['nome'], 'icona': s['icona'], 'nota': NOTE[nome],
               'liste': [x for x in s['liste'] if not LISTE_PRIVATE.search(x)],
               'tagNome': s['tagNome'], 'tag2Nome': s['tag2Nome'], 'voci': voci}


def editore(nome):
    """'Chora Media - Cecilia Sala' e 'Chora' diventano 'Chora Media', cosi il filtro raggruppa."""
    for inizio, pulito in (('Chora', 'Chora Media'), ('Il Post', 'Il Post'), ('OnePodcast', 'OnePodcast'),
                           ('RaiPlay Sound', 'RaiPlay Sound'), ('Will Media', 'Will Media')):
        if nome.startswith(inizio):
            return pulito
    return {'ultimo uomo': 'Ultimo Uomo', 'UltimoUomo': 'Ultimo Uomo', 'jonathan zenti': 'Jonathan Zenti'}.get(nome, nome)


def da_spotify(percorso, playlist_salvate):
    libreria = json.loads(Path(percorso).read_text(encoding='utf-8'))
    musica, podcast, viste = [], [], set()
    for i, (uri, titolo, sotto) in enumerate(libreria):
        tipo, ident = uri.split(':', 1)
        genere, _, autore = sotto.partition(' • ')
        voce = {'t': titolo.strip(), 'n': len(libreria) - i, 'u': f'https://open.spotify.com/{tipo}/{ident}'}
        if not voce['t']:
            continue  # podcast ritirati da Spotify: resta solo il codice
        if tipo == 'album':
            musica.append(dict(voce, s=autore, l=['Album'], g=[genere] if genere != 'Album' else []))
        elif tipo == 'artist':
            musica.append(dict(voce, l=['Artisti']))
        elif tipo == 'playlist' and voce['t'] not in PLAYLIST_PERSONALIZZATE:
            viste.add(voce['u'])
            musica.append(dict(voce, s=autore, l=['Playlist']))
        elif tipo == 'show':
            podcast.append(dict(voce, s=autore.strip(), l=['Podcast'], e=[editore(autore.strip())]))
    for v in playlist_salvate:  # quelle nelle cartelle, che la libreria mostra chiuse
        if '/playlist/' in v['u'] and v['u'] not in viste and v['t'] not in PLAYLIST_PERSONALIZZATE:
            musica.append({'t': v['t'], 's': v['s'], 'l': ['Playlist'], 'g': v['g'], 'u': v['u'], 'n': 0})
    base = {'tagNome': 'Tipo', 'tag2Nome': None}
    return [
        dict(base, id='musica', nome='Musica', icona='🎧', nota='Da Spotify: album salvati, artisti seguiti e playlist.',
             liste=['Album', 'Artisti', 'Playlist'], voci=[pulisci(v) for v in musica]),
        dict(base, id='podcast', nome='Podcast', icona='🎙️', nota='Da Spotify: podcast seguiti, con chi li produce come filtro.',
             liste=[], eNome='Produzione', voci=[{k: x for k, x in pulisci(v).items() if k != 'l'} for v in podcast]),
    ]


def main():
    database, spotify, esclusi = sys.argv[1:4]
    dati = leggi_database(database)
    fuori = {r.strip() for r in Path(esclusi).read_text(encoding='utf-8').splitlines() if r.strip()}
    salvate = next(s for s in dati['sezioni'] if s['id'] == 'spotify')['voci']
    sezioni = list(dal_database(dati)) + da_spotify(spotify, salvate)
    for s in sezioni:
        s['voci'] = [v for v in s['voci'] if v['t'] not in fuori]
    uscita = Path(__file__).resolve().parents[2] / 'database' / 'dati.js'
    uscita.write_text('window.DATA=' + json.dumps({'agg': dati['agg'], 'sezioni': sezioni}, ensure_ascii=False,
                                                  separators=(',', ':')) + ';\n', encoding='utf-8')
    print(uscita, uscita.stat().st_size, {s['id']: len(s['voci']) for s in sezioni})


if __name__ == '__main__':
    main()
