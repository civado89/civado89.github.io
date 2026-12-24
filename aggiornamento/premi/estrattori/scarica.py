"""Cartelle di lavoro e download delle fonti: una pagina si scarica la prima volta che un estrattore la chiede."""
import datetime, html, os, re, subprocess, time, urllib.parse

QUI = os.path.dirname(os.path.abspath(__file__)) + '/'
LAVORO = (os.environ.get('PREMI_LAVORO') or os.path.expanduser('~/dl/premi')).rstrip('/') + '/'
CART, H, O = LAVORO + 'x/', LAVORO + 'html/', LAVORO + 'siti/'
for _d in (CART, H, O):
    os.makedirs(_d, exist_ok=True)
ANNO = datetime.date.today().year
AGENTE = 'archivio-premi/1.0'
PAUSA = 1  # secondi tra due richieste
_ultima = 0.0


def prendi(url, dest, agente=None):
    """Scarica url in dest. Riprova sugli errori passeggeri; se la pagina non c'è solleva FileNotFoundError."""
    global _ultima
    if os.path.exists(dest):
        return dest
    if os.path.exists(dest + '.manca'):
        raise FileNotFoundError(url)
    codice, provvisorio = '000', f'{dest}.{os.getpid()}'
    for giro in range(6):
        time.sleep(max(0, PAUSA - (time.time() - _ultima)))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        c = ['curl', '-sL', '-m', '40', '-o', provvisorio, '-w', '%{http_code} %header{retry-after}'] + (['-A', agente] if agente else []) + [url]
        codice, _, attesa = subprocess.run(c, capture_output=True, text=True).stdout.partition(' ')
        _ultima = time.time()
        if codice == '200':
            os.replace(provvisorio, dest)
            return dest
        if codice in ('403', '404', '410'):
            break
        time.sleep((int(attesa) + 1 if attesa.isdigit() else 5) * (giro + 1))  # 429 = troppe richieste: dice quanto aspettare
    open(dest + '.manca', 'w').write(codice)
    print('NON SCARICATA', codice, url)
    raise FileNotFoundError(url)


def wiki(lingua, titolo):
    t = titolo.replace(' ', '_')
    return prendi(f'https://{lingua}.wikipedia.org/wiki/{urllib.parse.quote(t)}', f"{H}{lingua}/{t.replace('/', '%2F')}.html", AGENTE)


# file degli estrattori -> indirizzo sul sito ufficiale
SITI = {
    'origins.html': 'https://www.originsawards.net/origins-award-winners',
    'eisner.html': 'https://www.comic-con.org/awards/eisner-awards/',
    'harvey_win.html': 'https://www.harveyawards.com/en-us/winners.html',
    'harvey_prev.html': 'https://www.harveyawards.com/en-us/winners/previous-winners.html',
    'lca_albo-doro-2.html': 'https://luccacomicsawards.com/albo-doro-2/',
}
SITI.update({f'eis_{d}.html': f'https://www.comic-con.org/awards/eisner-awards/past-recipients/{p}-{d}/'
             for p, dd in (('past-recipients', ('1980s', '1990s', '2000s')), ('past-recipenties', ('2010s', '2020s'))) for d in dd})
SCHEMI = [
    (r'iga_(\d+)\.html', r'https://www.internationalgamersawards.net/winners/\1-winners'),
    (r'dt_(\d+)\.html', r'https://www.dicetower.com/dice-tower-awards-\1'),
    (r'bgyh_(\w+)\.html', r'https://boardgameoftheyear.org/\1'),
    (r'gda_([a-z-]+)\.html', r'https://www.giocodellanno.it/\1'),
    (r'hh_(\w+\.(?:php|html))', r'http://www.hahnlibrary.net/comics/awards/\1'),
]


def sito(nome):
    """Percorso locale di una pagina di un sito ufficiale."""
    if nome in SITI:
        return prendi(SITI[nome], O + nome)
    if nome.endswith('.txt'):  # versione solo testo della pagina omonima
        s = open(sito(nome[:-4] + '.html'), encoding='utf-8', errors='replace').read()
        s = re.sub(r'(?s)<(script|style|svg|head)\b.*?</\1>', '', s)
        s = re.sub(r'<(br|/p|/li|/h\d|/tr|/div|/td|/th)[^>]*>', '\n', s)
        s = re.sub(r'[ \t\xa0]+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
        open(O + nome, 'w').write(re.sub(r'\s*\n\s*', '\n', s))
        return O + nome
    m = re.fullmatch(r'origins_(\d{4})\.pdf', nome)
    if m:
        for h in re.findall(r'href="([^"]*\.pdf)"', open(sito('origins.html')).read()):
            a = re.search(r'(19|20)\d\d', h.rsplit('/', 1)[1])
            if a and a[0] == m[1]:
                return prendi(urllib.parse.urljoin(SITI['origins.html'], h), O + nome)
        raise FileNotFoundError(nome)
    for schema, url in SCHEMI:
        m = re.fullmatch(schema, nome)
        if m:
            return prendi(m.expand(url), O + nome)
    raise FileNotFoundError(nome)
