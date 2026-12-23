#!/usr/bin/env python3
"""Costruisce database/dati.js, i dati del canale "Il database di Stefano".

Uso: python3 costruisci.py database.html spotify.json esclusi.txt

- database.html: il database personale completo, che sta solo sul computer di Stefano e NON va nel repo.
- spotify.json: la libreria Spotify, lista di [uri senza "spotify:", titolo, sottotitolo] in ordine di libreria.
- esclusi.txt: titoli da lasciare fuori dal sito, uno per riga. Nemmeno questo va nel repo.

Prima, se ci sono film o serie nuovi: python3 wikidata.py database.html, che completa registi e ideatori in wikidata.json.

Campi di ogni voce: t titolo, st stato, l liste, a autori, p paesi, g generi, g2 altro filtro, n2 giocatori,
s sottotitolo, y anno, d data, dl significato della data, n ordine, u link.
I filtri di ogni sezione stanno in FILTRI: campo, nome, ordine fisso (o None: dal più frequente), e "autore" se si cerca per nome.

Il sito è pubblico: escono solo le sezioni elencate in SEZIONI, il resto del database non viene mai scritto.
"""
import json
import re
import sys
from pathlib import Path

SEZIONI = ['film', 'serie', 'libri', 'giochi', 'videogiochi']  # più musica e podcast, da Spotify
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
CAMPI = ('t', 'st', 'l', 'a', 'p', 'g', 'g2', 'n2', 's', 'y', 'd', 'dl', 'n', 'u')
STATI = {  # prime voci della "Lista" del database: dicono a che punto è la voce, non da quale lista viene
    'film': ['Visti', 'Rivisti', 'Da vedere'],
    'serie': ['Viste', 'In corso', 'In attesa di nuovi episodi', 'Abbandonate', 'Da vedere'],
}
FILTRI = {
    'film': [('st', 'Stato'), ('l', 'Lista di provenienza'), ('p', "Paese d'origine"), ('a', 'Regista'), ('g', 'Genere'), ('dec', 'Decennio')],
    'serie': [('st', 'Stato'), ('l', 'Lista di provenienza'), ('p', "Paese d'origine"), ('a', 'Autore'), ('g', 'Genere'), ('dec', 'Decennio')],
    'libri': [('l', 'Scaffale'), ('a', 'Autore'), ('g', 'Genere'), ('g2', 'Formato'), ('dec', 'Decennio')],
    'giochi': [('l', 'Lista'), ('a', 'Autore'), ('n2', 'Giocatori'), ('g', 'Categoria'), ('g2', 'Durata')],
    'videogiochi': [('l', 'Lista'), ('a', 'Studio'), ('g', 'Genere'), ('g2', 'Piattaforma'), ('dec', 'Decennio')],
    'musica': [('l', 'Tipo'), ('a', 'Artista'), ('g', 'Formato')],
    'podcast': [('a', 'Produzione')],
}
ORDINE = {'n2': ['Solitario', 'In due', 'Party (6+)'], 'g2': ['fino a 30 min', '30-60 min', '1-2 ore', 'oltre 2 ore']}

# Wikidata usa centinaia di etichette di genere quasi uguali: qui diventano una lista corta. Una voce può avere più generi
# ("commedia drammatica" conta come commedia e come drammatico). Quello che non corrisponde a nulla resta com'è.
GENERI = [(re.compile(r, re.I), nome) for r, nome in (
    (r'dramma|tragicommedia|^psicologico$', 'Drammatico'),
    (r'commedia|comedy|comico|umoris|umorismo|parodia|satira|sitcom|cinepanettone|cabaret', 'Commedia'),
    (r'stand-up|cabaret', 'Stand-up'),
    (r'thriller', 'Thriller'),
    (r'orrore|horror|splatter|slasher|zombi|licantropi|mostri|fantasmi|gotico', 'Horror'),
    (r'fantascienza|distopico|apocalittico|cyberpunk|biopunk|steampunk|space opera|invasione aliena|retro-futurismo|ucroni', 'Fantascienza'),
    (r'fantasy|fantastic|fiabesco|soprannatural|realismo magico', 'Fantasy'),
    (r"d'azione|arti marziali|wuxia|chambara|vigilanti|revenge|catastrofico", 'Azione'),
    (r'avventura|sopravvivenza|pirati|road movie|robinsonata|caccia al tesoro', 'Avventura'),
    (r'polizi|gangster|noir|caper|buddy cop|hood film|polar|carcerario|detective', 'Poliziesco e noir'),
    (r'giall|mistero|detective', 'Giallo e mistero'),
    (r'spionaggio', 'Spionaggio'),
    (r'giudiziario|legale', 'Giudiziario'),
    (r'politic', 'Politico'),
    (r'sentimentale|romantic|romantasy|screwball', 'Sentimentale'),
    (r'erotic', 'Erotico'),
    (r'storic|costume|peplum|epico', 'Storico'),
    (r'guerra', 'Guerra'),
    (r'biografic', 'Biografico'),
    (r'(?<!falso )documentari|docu-drama', 'Documentario'),
    (r'mockumentary|falso documentario', 'Falso documentario'),
    (r'music|concerto', 'Musicale'),
    (r'animazione|animat|anime|claymation|puppet animation|tecnica mista', 'Animazione'),
    (r'\banime\b', 'Anime'),
    (r'supereroi', 'Supereroi'),
    (r'western', 'Western'),
    (r'lgbt', 'LGBTQ+'),
    (r'famigli|bambini', 'Per famiglie'),
    (r'formazione|adolescenti|scuola superiore', 'Adolescenza e formazione'),
    (r'natalizio', 'Natale'),
    (r'\bsport|calcio|football|pallacanestro', 'Sport'),
    (r'^TV$', 'Film TV'),
    (r'talk show|reality|game show', 'Talk e reality'),
)]
GENERI_IGNORATI = {'buddy film', 'con flashback', 'collettivo', 'indipendente', 'muto', "cinema d'essai", 'film-chiavistello', 'slice of life',
                   'sul salvatore bianco', 'serie antologica', 'genere di fumetto'}
NOMI = {  # etichette di Goodreads, BoardGameGeek e GameTrack
    'libri': {'graphic-novels': 'Graphic novel', 'essays': 'Saggi', 'novels': 'Romanzi', 'reference': 'Consultazione',
              'biography': 'Biografie', 'comedy': 'Umorismo', 'travel-guides': 'Guide di viaggio', 'catalogues': 'Cataloghi',
              'professionals': 'Lavoro', 'photobook': 'Fotografia', 'cookbook': 'Cucina', 'paper': 'Carta', 'kindle': 'Kindle',
              'kindle-unlimited': 'Kindle Unlimited', 'audible': 'Audible', 'ibooks': 'Apple Books', 'storytel': 'Storytel'},
    'giochi': {'Card Game': 'Carte', 'Deduction': 'Deduzione', 'Party Game': 'Party game', 'Economic': 'Economico', 'Bluffing': 'Bluff',
               'Adventure': 'Avventura', 'Puzzle': 'Rompicapo', 'Murder / Mystery': 'Giallo e mistero', 'Humor': 'Umorismo',
               'City Building': 'Costruzione di città', 'Exploration': 'Esplorazione', 'Word Game': 'Parole',
               'Spies / Secret Agents': 'Spie', 'Animals': 'Animali', 'Real-time': 'In tempo reale', 'Sports': 'Sport',
               'Fighting': 'Combattimento', 'Political': 'Politica', 'Modern Warfare': 'Guerra moderna',
               'Industry / Manufacturing': 'Industria', 'Medieval': 'Medioevo', 'Territory Building': 'Conquista del territorio',
               'Environmental': 'Ambiente', 'Racing': 'Corse', 'Science Fiction': 'Fantascienza', 'Dice': 'Dadi', 'Travel': 'Viaggi',
               'Abstract Strategy': 'Astratto', 'Negotiation': 'Trattativa', 'Novel-based': 'Da un romanzo', 'Nautical': 'Mare',
               'Mature / Adult': 'Per adulti', 'Farming': 'Agricoltura', 'Mythology': 'Mitologia', 'Ancient': 'Antichità',
               'Civilization': 'Civiltà', 'Comic Book / Strip': 'Fumetti', 'Collectible Components': 'Collezionabile',
               'World War II': 'Seconda guerra mondiale', 'Movies / TV / Radio theme': 'Cinema e TV', 'Book': 'Libro',
               'Action / Dexterity': 'Destrezza', 'Post-Napoleonic': 'Ottocento', 'Pirates': 'Pirati', 'Music': 'Musica',
               'Medical': 'Medicina', 'Aviation / Flight': 'Aviazione', 'Space Exploration': 'Spazio', 'Number': 'Numeri',
               'Trains': 'Treni', 'Math': 'Matematica', 'Memory': 'Memoria', 'Educational': 'Educativo', 'Miniatures': 'Miniature',
               'Zombies': 'Zombie'},
    'videogiochi': {'Adventure': 'Avventura', 'Simulator': 'Simulazione', 'Puzzle': 'Rompicapo', 'Strategy': 'Strategia',
                    'Racing': 'Corse', 'Shooter': 'Sparatutto', 'Platformer': 'Piattaforme', 'Point-and-click': 'Punta e clicca',
                    'Card/Board Game': 'Carte e da tavolo', "Beat 'em up": 'Picchiaduro a scorrimento', 'Fighting': 'Picchiaduro',
                    'Turn Based': 'A turni', 'Tactical': 'Tattico', 'PS Plus | Locked': 'PS Plus scaduto'},
}


def pulisci(voce):
    return {k: voce[k] for k in CAMPI if voce.get(k)}


def unici(valori):
    return list(dict.fromkeys(valori))


def generi(etichette):
    fuori = []
    for x in etichette:
        trovati = [nome for r, nome in GENERI if r.search(x)]
        if not trovati and x not in GENERI_IGNORATI:
            print('genere senza corrispondenza:', x)
            trovati = [x[:1].upper() + x[1:]]
        fuori += trovati
    return unici(fuori)


def nome_cognome(autore):
    """Goodreads scrive 'Moore, Alan'."""
    cognome, virgola, nome = autore.partition(', ')
    return f'{nome} {cognome}' if virgola else autore


def leggi_database(percorso):
    testo = Path(percorso).read_text(encoding='utf-8')
    return json.JSONDecoder().raw_decode(testo[testo.index('const DATA=') + 11:])[0]


def dal_database(dati):
    tutte = {s['id']: s for s in dati['sezioni']}
    wikidata = json.loads(Path(__file__).with_name('wikidata.json').read_text(encoding='utf-8'))
    for nome in SEZIONI:
        s = tutte[nome]
        stati, nomi, voci = STATI.get(nome, []), NOMI.get(nome, {}), []
        for v in s['voci']:
            v = dict(v, l=[x for x in v['l'] if not LISTE_PRIVATE.search(x)])
            v['st'] = [x for x in v['l'] if x in stati]
            v['l'] = [x for x in v['l'] if x not in stati]
            if nome in ('film', 'serie'):
                codice = re.search(r'/title/(tt\d+)', v.get('u') or '')
                extra = wikidata.get(codice[1], {}) if codice else {}
                v['a'] = (v['s'].split(', ') if nome == 'film' and v['s'] else []) or extra.get('a', [])
                v['p'] = unici(PAESI.get(x, x) for x in v.get('g2') or extra.get('p', []))
                v['g'], v['g2'] = generi(v.get('g') or []), []
                if nome == 'film':
                    v['s'] = ''  # il regista si mostra dal campo autori
            else:
                if nome == 'giochi':  # "autori · 2-4 giocatori · durata"
                    autori, giocatori = re.fullmatch(r'(?:(.*?) · )?([\d-]+ giocator[ei]) · .*', v['s']).groups()
                    minimo, _, massimo = giocatori.split()[0].partition('-')
                    v['a'] = autori.split(', ') if autori else []
                    v['s'] = f'{minimo} giocatori' if minimo == massimo else giocatori
                    v['n2'] = [x for x in v['g'] if x in ORDINE['n2']]
                    v['g'] = [x for x in v['g'] if x not in ORDINE['n2']]
                else:
                    v['a'] = [nome_cognome(v['s']) if nome == 'libri' else v['s']] if v['s'] else []
                    v['s'] = ''
                for k in ('g', 'g2'):
                    v[k] = [nomi.get(x, x) for x in v.get(k) or []]
            # le date di visione dei film e quelle "in lista" sono date di uscita o di importazione, non reali
            if nome in ('film', 'videogiochi') or v.get('dl') == 'in lista':
                v['d'] = v['dl'] = ''
            voci.append(pulisci(v))
        liste = [x for x in s['liste'] if not LISTE_PRIVATE.search(x)]
        yield sezione(nome, s['nome'], s['icona'], NOTE[nome], voci,
                      {'st': stati, 'l': [x for x in liste if x not in stati], **(ORDINE if nome == 'giochi' else {})})


def sezione(ident, nome, icona, nota, voci, ordini):
    filtri = [{'k': k, 'nome': n, **({'ordine': ordini[k]} if ordini.get(k) else {}), **({'autore': 1} if k == 'a' else {})}
              for k, n in FILTRI[ident]]
    return {'id': ident, 'nome': nome, 'icona': icona, 'nota': nota, 'filtri': filtri, 'voci': voci}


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
            musica.append(dict(voce, a=[autore] if autore else [], l=['Album'], g=[genere]))
        elif tipo == 'artist':
            musica.append(dict(voce, a=[voce['t']], l=['Artisti']))
        elif tipo == 'playlist' and voce['t'] not in PLAYLIST_PERSONALIZZATE:
            viste.add(voce['u'])
            musica.append(dict(voce, s=autore, l=['Playlist']))
        elif tipo == 'show':
            podcast.append(dict(voce, s=autore.strip(), a=[editore(autore.strip())] if autore.strip() else []))
    for v in playlist_salvate:  # quelle nelle cartelle, che la libreria mostra chiuse
        if '/playlist/' in v['u'] and v['u'] not in viste and v['t'] not in PLAYLIST_PERSONALIZZATE:
            musica.append({'t': v['t'], 's': v['s'], 'l': ['Playlist'], 'u': v['u'], 'n': 0})
    return [
        sezione('musica', 'Musica', '🎧', 'Da Spotify: album salvati, artisti seguiti e playlist.',
                [pulisci(v) for v in musica], {'l': ['Album', 'Artisti', 'Playlist']}),
        sezione('podcast', 'Podcast', '🎙️', 'Da Spotify: podcast seguiti, con chi li produce come filtro.',
                [pulisci(v) for v in podcast], {}),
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
