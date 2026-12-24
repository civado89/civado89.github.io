"""Esegue un estrattore un'istruzione alla volta.

Ogni riga principale di un estrattore riguarda un premio, o un gruppo di premi: se una pagina ha cambiato forma
si perde solo quel pezzo e gli altri vanno avanti. Lo stesso vale per i singoli giri dei cicli principali.
Uso: python passi.py bg.py
"""
import ast, importlib.abc, importlib.util, os, sys, traceback

QUI = os.path.dirname(os.path.abspath(__file__)) + '/'
GUASTI = []


def _guasto(nome, riga):
    e = sys.exc_info()[1]
    tb = traceback.extract_tb(e.__traceback__)
    riga = next((t.lineno for t in reversed(tb) if t.filename.endswith(nome)), riga)
    GUASTI.append(f'{nome}:{riga} {type(e).__name__}: {str(e)[:120]}')
    print('GUASTO', GUASTI[-1])


def _prova(nodi, nome, riga):
    h = ast.parse(f'try:\n pass\nexcept Exception:\n __guasto__({nome!r}, {riga})').body[0]
    h.body = nodi
    return ast.fix_missing_locations(h)


def _ciclo(n, nome):
    """for a in b: corpo  ->  for a in b: try: corpo except Exception: segnala"""
    n.body = [_prova(n.body, nome, n.lineno)]
    return n


A_PASSI = {'spagna'}  # funzioni lunghe che contengono molti premi: anche il loro corpo va un'istruzione alla volta


def _spezza(f, nome):
    f.body = [x if isinstance(x, (ast.FunctionDef, ast.Return, ast.Import, ast.ImportFrom)) else
              _prova([_ciclo(x, nome) if isinstance(x, ast.For) else x], nome, x.lineno) for x in f.body]
    return f


def esegui(sorgente, ns, nome):
    ns['__guasto__'] = _guasto
    def giro(corpo):
        for nodo in corpo:
            if isinstance(nodo, ast.If) and isinstance(nodo.test, ast.Compare) and getattr(nodo.test.left, 'id', '') == '__name__':
                if ns.get('__name__') == '__main__':
                    giro(nodo.body)
                continue
            if isinstance(nodo, ast.For):
                nodo = _ciclo(nodo, nome)
            if isinstance(nodo, ast.FunctionDef) and nodo.name in A_PASSI:
                nodo = _spezza(nodo, nome)
            try:
                exec(compile(ast.Module([nodo], []), QUI + nome, 'exec'), ns)
            except Exception:
                _guasto(nome, nodo.lineno)
    giro(ast.parse(sorgente).body)


class _Importa(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """anche gli estrattori importati da un altro estrattore vanno a passi"""
    MODULI = {'fu1', 'fu2', 'fu3es'}

    def find_spec(self, nome, percorso=None, target=None):
        if nome in self.MODULI:
            return importlib.util.spec_from_loader(nome, self)

    def create_module(self, spec):
        return None

    def exec_module(self, m):
        esegui(open(f'{QUI}{m.__name__}.py').read(), m.__dict__, m.__name__ + '.py')


if __name__ == '__main__':
    sys.modules['passi'] = sys.modules['__main__']
    sys.path.insert(0, QUI)
    sys.meta_path.insert(0, _Importa())
    f = sys.argv.pop(1)
    esegui(open(QUI + f).read(), {'__name__': '__main__', '__file__': QUI + f}, f)
    if GUASTI:
        import json
        from scarica import CART
        json.dump(GUASTI, open(f'{CART}guasti_{f}.json', 'w'), ensure_ascii=False)
