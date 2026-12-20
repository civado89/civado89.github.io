"""Funzioni comuni: lettura e riscrittura dei dati incorporati negli index.html degli archivi.

Ogni archivio è un unico HTML con i dati in letterali JSON (let DATA=..., const CLUB=..., ecc.).
L'aggiornamento non rigenera la pagina da un template: sostituisce solo i letterali,
così l'interfaccia resta identica a quella pubblicata e le stagioni chiuse non vengono toccate.
"""
import json, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio',
        'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre']
_dec = json.JSONDecoder()


def J(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def oggi():
    d = datetime.date.today()
    return f'{d.day} {MESI[d.month - 1]} {d.year}'


def dl(*p):
    """Cartella di lavoro per i download (non versionata)."""
    base = os.environ.get('DL') or os.path.expanduser('~/dl')
    d = os.path.join(base, *p)
    os.makedirs(d, exist_ok=True)
    return d


class Pagina:
    def __init__(self, archivio):
        self.path = os.path.join(ROOT, archivio, 'index.html')
        self.t = open(self.path, encoding='utf-8').read()

    def _pos(self, marker):
        i = self.t.index(marker) + len(marker)
        _, e = _dec.raw_decode(self.t, i)
        return i, e

    def get(self, marker):
        i, e = self._pos(marker)
        return json.loads(self.t[i:e])

    def set(self, marker, obj):
        i, e = self._pos(marker)
        self.t = self.t[:i] + J(obj) + self.t[e:]

    def save(self):
        tmp = self.path + '.tmp'
        open(tmp, 'w', encoding='utf-8').write(self.t)
        os.replace(tmp, self.path)


def sostituisci_stagione(data, s):
    """Mette la stagione s al posto di quella con lo stesso codice, o la aggiunge in fondo."""
    for k, x in enumerate(data):
        if x['c'] == s['c']:
            data[k] = s
            return 'aggiornata'
    data.append(s)
    return 'aggiunta'
