#!/usr/bin/env python3
"""Costruisce database/dati.js, i dati del canale "Il database di Stefano".

Uso: python3 costruisci.py database.html spotify.json esclusi.txt goodreads.json bgg.json

- database.html: il database personale completo, che sta solo sul computer di Stefano e NON va nel repo.
- spotify.json: la libreria Spotify, lista di [uri senza "spotify:", titolo, sottotitolo] in ordine di libreria.
- esclusi.txt: titoli da lasciare fuori dal sito, uno per riga, anche nella forma "sezione: titolo". Nemmeno questo va nel repo, e i titoli non si nominano qui.
- goodreads.json, bgg.json: le esportazioni delle due fonti, da cui si prende solo il voto medio dei lettori e dei giocatori. Non vanno nel repo.

Prima di pubblicare: python3 controlla.py, che confronta il risultato con la versione già sul sito.

L'esportazione di WeTrakr non contiene registi e ideatori. Se ci sono film o serie nuovi: python3 wikidata.py database.html,
poi questo script, poi node wetrakr.js, che legge le schede sul sito per i titoli ancora incompleti, poi di nuovo questo script.

Voti (mai quelli di Stefano, sempre quelli pubblici): Rotten Tomatoes per film e serie, che wetrakr.js e poi rottentomatoes.py scrivono in voti_rt.json;
Goodreads e BoardGameGeek dalle esportazioni; OpenCritic per i videogiochi, che videogiochi.py scrive in voti_videogiochi.json.
Chi non ha voto resta senza: la pagina lo dice.

Campi di ogni voce: t titolo, st stato, l liste, a autori, p paesi, g generi, g2 altro filtro, n2 giocatori,
s sottotitolo, y anno, d data, dl significato della data, n ordine, u link, v voto, vn numero di recensioni, vp voto del pubblico (solo Rotten Tomatoes).
I filtri di ogni sezione stanno in FILTRI: campo, nome, ordine fisso (o None: dal più frequente), e "autore" se si cerca per nome.

Il sito è pubblico: escono solo le sezioni elencate in SEZIONI, il resto del database non viene mai scritto.
"""
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

SEZIONI = ['film', 'serie', 'libri', 'giochi', 'videogiochi']  # più musica e podcast, da Spotify, e quelle di altre_sezioni()
LISTE_PERSONE = {'Registi': 'Registi', 'Comedians': 'Comici'}  # solo queste: chi sta in altre liste non esce
RUOLI = {'Directing': 'Regia', 'Acting': 'Recitazione', 'Writing': 'Sceneggiatura'}
LISTE_PRIVATE = re.compile(r'famiglia', re.I)
PLAYLIST_PERSONALIZZATE = {'Release Radar', 'Discover Weekly', 'I tuoi brani più ascoltati'}  # cambiano per chi le apre
NOTE = {
    'film': 'Da WeTrakr: film visti e liste personali.',
    'serie': 'Da WeTrakr: stato di visione e liste personali.',
    'libri': 'Da Goodreads: scaffali come liste, genere e formato come filtri.',
    'giochi': 'Da BoardGameGeek: collezione e lista dei desideri.',
    'videogiochi': 'Da GameTrack: libreria e lista dei desideri.',
    'persone': 'Da WeTrakr: registi e comici seguiti.',
    'youtube': 'Da YouTube: canali seguiti. Il tema è assegnato in automatico da nome e descrizione.',
    'substack': 'Da Substack: pubblicazioni seguite, con il tema assegnato in automatico.',
    'newsletter': 'Newsletter ricevute via email: si parte dall\'editore, poi il tema.',
}
PAESI = {'AF': 'Afghanistan', 'BA': 'Bosnia ed Erzegovina', 'CL': 'Cile', 'DZ': 'Algeria', 'EE': 'Estonia', 'HR': 'Croazia',
         'IS': 'Islanda', 'JO': 'Giordania', 'LB': 'Libano', 'LU': 'Lussemburgo', 'LV': 'Lettonia', 'MA': 'Marocco',
         'MK': 'Macedonia del Nord', 'PH': 'Filippine', 'PS': 'Palestina', 'QA': 'Qatar', 'RS': 'Serbia', 'SG': 'Singapore',
         'SI': 'Slovenia', 'TH': 'Thailandia', 'VE': 'Venezuela', 'ZA': 'Sudafrica',
         'AR': 'Argentina', 'AT': 'Austria', 'AU': 'Australia', 'BE': 'Belgio', 'BR': 'Brasile', 'CA': 'Canada', 'CH': 'Svizzera',
         'DE': 'Germania', 'ES': 'Spagna', 'FI': 'Finlandia', 'FR': 'Francia', 'GB': 'Regno Unito', 'IL': 'Israele', 'IT': 'Italia',
         'JP': 'Giappone', 'KR': 'Corea del Sud', 'NZ': 'Nuova Zelanda', 'PL': 'Polonia', 'TR': 'Turchia', 'US': "Stati Uniti d'America"}
CAMPI = ('t', 'st', 'l', 'a', 'p', 'g', 'g2', 'n2', 's', 'y', 'd', 'dl', 'n', 'u', 'v', 'vn', 'vp')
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
    'persone': [('l', 'Lista'), ('g', 'Ruolo')],
    'youtube': [('g', 'Tema'), ('g2', 'Iscritti al canale')],
    'substack': [('g', 'Tema')],
    'newsletter': [('a', 'Editore'), ('g', 'Tema')],
}
ISCRITTI = [(1e6, 'Oltre 1 milione'), (1e5, '100 mila - 1 milione'), (1e4, '10-100 mila'), (0, 'Meno di 10 mila')]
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
GENERI_WETRAKR = {  # le schede sul sito sono in inglese
    'Action': 'Azione', 'Adventure': 'Avventura', 'Animation': 'Animazione', 'Anime': 'Anime', 'Comedy': 'Commedia',
    'Crime': 'Poliziesco e noir', 'Documentary': 'Documentario', 'Drama': 'Drammatico', 'Family': 'Per famiglie',
    'Fantasy': 'Fantasy', 'History': 'Storico', 'Horror': 'Horror', 'Kids': 'Per famiglie', 'Music': 'Musicale',
    'Mystery': 'Giallo e mistero', 'Politics': 'Politico', 'Reality': 'Talk e reality', 'Romance': 'Sentimentale', 'Science Fiction': 'Fantascienza',
    'Soap': 'Soap opera', 'Talk': 'Talk e reality', 'Thriller': 'Thriller', 'TV Movie': 'Film TV', 'War': 'Guerra', 'Western': 'Western',
}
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
    return {k: voce[k] for k in CAMPI if voce.get(k) or (k in ('v', 'vp') and voce.get(k) == 0)}  # su Rotten Tomatoes lo 0% esiste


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


def generi_wetrakr(etichette):
    singole = [x for e in etichette for x in e.replace('Sci-Fi', 'Science Fiction').split(' & ')]
    for x in singole:
        if x not in GENERI_WETRAKR:
            print('genere di WeTrakr senza corrispondenza:', x)
    return unici(GENERI_WETRAKR[x] for x in singole if x in GENERI_WETRAKR)


def nome_cognome(autore):
    """Goodreads scrive 'Moore, Alan'."""
    cognome, virgola, nome = autore.partition(', ')
    return f'{nome} {cognome}' if virgola else autore


def leggi_database(percorso):
    testo = Path(percorso).read_text(encoding='utf-8')
    return json.JSONDecoder().raw_decode(testo[testo.index('const DATA=') + 11:])[0]


def unisci_varianti(voci):
    """'Bong Joon-ho' e 'Bong Joon Ho' sono la stessa persona: vale la grafia più usata."""
    grafie = {}
    chiave = lambda n: re.sub(r'[^a-z]', '', unicodedata.normalize('NFD', n).lower()) or n
    for v in voci:
        for n in v.get('a', []):
            grafie.setdefault(chiave(n), Counter())[n] += 1
    for v in voci:
        if v.get('a'):
            v['a'] = unici(grafie[chiave(n)].most_common(1)[0][0] for n in v['a'])


def leggi_voti(goodreads, bgg):
    """Per ogni sezione, codice o titolo -> (voto, recensioni, voto del pubblico). Nelle esportazioni 0 vuol dire che nessuno ha votato."""
    qui = lambda nome: json.loads(Path(__file__).with_name(nome).read_text(encoding='utf-8'))
    export = lambda nome: json.loads(Path(nome).read_text(encoding='utf-8'))
    rt = {k: (x.get('c'), x.get('nc'), x.get('p')) for k, x in qui('voti_rt.json').items()}
    return {
        'film': rt, 'serie': rt,
        'libri': {x['id']: (float(x['media'] or 0) or None,) for x in export(goodreads)['libri']},
        'giochi': {str(x['id']): (round(x['bgg_rating'] or 0, 1) or None,) for x in export(bgg)['collezione']},
        'videogiochi': {k: (x.get('c'), x.get('nc')) for k, x in qui('voti_videogiochi.json').items()},
    }


def codice_voto(nome, v):
    """La chiave con cui la fonte del voto conosce la voce: il codice nel link o, per i videogiochi, il titolo."""
    m = re.search({'libri': r'/show/(\d+)', 'giochi': r'/boardgame/(\d+)'}.get(nome, r'(tt\d+|(?:movie|tv)/\d+)'), v.get('u') or '')
    return v['t'] if nome == 'videogiochi' else m and m[1]


def dal_database(dati, voti):
    tutte = {s['id']: s for s in dati['sezioni']}
    wikidata, wetrakr = (json.loads(Path(__file__).with_name(n).read_text(encoding='utf-8')) if Path(__file__).with_name(n).exists() else {}
                         for n in ('wikidata.json', 'wetrakr.json'))
    for nome in SEZIONI:
        s = tutte[nome]
        stati, nomi, voci = STATI.get(nome, []), NOMI.get(nome, {}), []
        for v in s['voci']:
            if v['t'].startswith('(id tmdb:'):
                continue  # doppioni senza titolo: lo stesso codice c'è anche col nome giusto
            v = dict(v, l=[x for x in v['l'] if not LISTE_PRIVATE.search(x)])
            v['st'] = [x for x in v['l'] if x in stati]
            v['l'] = [x for x in v['l'] if x not in stati]
            if nome in ('film', 'serie'):
                codice = re.search(r'(tt\d+)|themoviedb\.org/((?:movie|tv)/\d+)', v.get('u') or '')
                codice = codice and (codice[1] or codice[2])
                extra, sito = wikidata.get(codice, {}), wetrakr.get(codice, {})
                v['t'] = sito.get('t') or v['t']  # qualche serie arriva col solo codice
                if nome == 'film':
                    v['a'] = (v['s'].split(', ') if v['s'] else []) or extra.get('a') or sito.get('a')
                else:  # l'ideatore di WeTrakr, poi Wikidata, poi il regista se è uno solo o quasi
                    v['a'] = sito.get('a') or extra.get('a') or (sito.get('r') if len(sito.get('r') or []) <= 3 else [])
                v['p'] = unici(PAESI.get(x, x) for x in v.get('g2') or extra.get('p') or sito.get('p') or [])
                v['g'], v['g2'] = generi(v.get('g') or []) or generi_wetrakr(sito.get('g') or []), []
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
            v.update(zip(('v', 'vn', 'vp'), voti[nome].get(codice_voto(nome, v), ())))
            voci.append(pulisci(v))
        unisci_varianti(voci)
        liste = [x for x in s['liste'] if not LISTE_PRIVATE.search(x)]
        yield sezione(nome, s['nome'], s['icona'], NOTE[nome], voci,
                      {'st': stati, 'l': [x for x in liste if x not in stati], **(ORDINE if nome == 'giochi' else {})})


def sezione(ident, nome, icona, nota, voci, ordini):
    filtri = [{'k': k, 'nome': n, **({'ordine': ordini[k]} if ordini.get(k) else {}), **({'autore': 1} if k == 'a' else {})}
              for k, n in FILTRI[ident]]
    return {'id': ident, 'nome': nome, 'icona': icona, 'nota': nota, 'filtri': filtri, 'voci': voci}


def fascia_iscritti(etichette):
    """'19.2M iscritti' diventa 'Oltre 1 milione'. Alcuni canali non dicono quanti sono."""
    m = re.match(r'([\d.]+)([KM]?) ', etichette[0]) if etichette else None
    if not m:
        return []
    quanti = float(m[1]) * {'': 1, 'K': 1e3, 'M': 1e6}[m[2]]
    return [next(nome for soglia, nome in ISCRITTI if quanti >= soglia)]


def senza_parametri(indirizzo):
    """Substack aggiunge ai link un codice dopo il '?'; le pubblicazioni in chiusura hanno un indirizzo provvisorio."""
    return '' if '//pendingdeletion' in indirizzo else indirizzo.split('?')[0]


def altre_sezioni(dati):
    """Persone, YouTube, Substack e newsletter: qui si copiano solo i campi elencati, mai la voce intera, perché
    nel database ci sono anche indirizzi email, conteggi della posta, etichette e descrizioni che non devono uscire."""
    tutte = {s['id']: s for s in dati['sezioni']}
    persone = [{'t': v['t'], 'l': [LISTE_PERSONE[x] for x in v['l'] if x in LISTE_PERSONE], 'g': [RUOLI.get(x, x) for x in v['g']],
                'u': v['u']} for v in tutte['persone']['voci'] if any(x in LISTE_PERSONE for x in v['l'])]
    youtube = [{'t': v['t'], 's': v['s'], 'g': v['g'], 'g2': fascia_iscritti(v['g2']), 'u': v['u']} for v in tutte['youtube']['voci']]
    substack = [{'t': v['t'].strip(), 'g': v['g'], 'u': senza_parametri(v['u'])} for v in tutte['substack']['voci']]
    newsletter = [{'t': v['t'], 'a': v['e'], 'g': v['g']} for v in tutte['gmail']['voci']]
    for ident, nome, icona, voci, ordini in (
            ('persone', 'Registi e comici', '🎭', persone, {'l': list(LISTE_PERSONE.values())}),
            ('youtube', 'YouTube', '▶️', youtube, {'g2': [nome for _, nome in ISCRITTI]}),
            ('substack', 'Substack', '✉️', substack, {}),
            ('newsletter', 'Newsletter', '📨', newsletter, {})):
        yield sezione(ident, nome, icona, NOTE[ident], [pulisci(v) for v in voci], ordini)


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
    database, spotify, esclusi, goodreads, bgg = sys.argv[1:6]
    dati = leggi_database(database)
    fuori = {r.strip() for r in Path(esclusi).read_text(encoding='utf-8').splitlines() if r.strip()}
    salvate = next(s for s in dati['sezioni'] if s['id'] == 'spotify')['voci']
    sezioni = list(dal_database(dati, leggi_voti(goodreads, bgg))) + da_spotify(spotify, salvate) + list(altre_sezioni(dati))
    for s in sezioni:
        s['voci'] = [v for v in s['voci'] if v['t'] not in fuori and f'{s["id"]}: {v["t"]}' not in fuori]
    uscita = Path(__file__).resolve().parents[2] / 'database' / 'dati.js'
    uscita.write_text('window.DATA=' + json.dumps({'agg': dati['agg'], 'sezioni': sezioni}, ensure_ascii=False,
                                                  separators=(',', ':')) + ';\n', encoding='utf-8')
    print(uscita, uscita.stat().st_size, {s['id']: len(s['voci']) for s in sezioni})


if __name__ == '__main__':
    main()
