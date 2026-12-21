"""Riscarica le copie pubbliche dei progetti Muse (Cibo e Luoghi, Tifoserie di sinistra).

Le copie pubbliche di Muse sono pagine statiche: un index.html e un assets/data.js con tutti i dati.
Muse le serve dentro un iframe su un dominio a parte, raggiungibile solo passando dalla pagina di
condivisione: per questo apriamo il link pubblico in un browser vero (Playwright) e scarichiamo i due
file dall'iframe, come farebbe un visitatore. Se un controllo non torna, la copia nel sito resta com'era.

Uso: python aggiornamento/muse/aggiorna.py
Variabile facoltativa CHROMIUM_PATH per usare un Chromium già installato.
"""
import os, re, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PROGETTI = [
    {'cartella': 'cibo-e-luoghi', 'var': 'CIBO_DATA',
     'url': 'https://muse.ai/s/cibo-e-luoghi-copia-pubblica-dn6xa8guxgxhxsb/adFeJZO0Rim7qeaf3qgJzgRJ9HQZYzpjkGfHvKoLJgw'},
    {'cartella': 'tifoserie-di-sinistra', 'var': 'TIFO_DATA',
     'url': 'https://muse.ai/s/tifoserie-di-sinistra-copia-pubblica-fxu6xa8hp5hxv3/V7MOLJNS6DvFVOkXvTI1JC3kyUliTARO_YADzxCg2ik'},
]

# file della copia pubblica, relativi alla radice dell'app Muse
FILE = ['index.html', 'assets/data.js']


def scarica(browser, url):
    pagina = browser.new_page()
    try:
        pagina.goto(url, wait_until='networkidle', timeout=90000)
        frame = None
        for _ in range(60):
            frame = next((f for f in pagina.frames if 'metaaiusercontent.com' in f.url), None)
            if frame and frame.url.endswith('index.html'):
                break
            pagina.wait_for_timeout(1000)
        if not frame:
            raise RuntimeError("iframe dell'app non trovato")
        frame.wait_for_load_state('networkidle')
        return frame.evaluate("""async (files) => {
            const o = {};
            for (const f of files) {
                const r = await fetch(new URL(f, location.href), {cache: 'no-store'});
                if (!r.ok) throw new Error(f + ': HTTP ' + r.status);
                o[f] = await r.text();
            }
            return o;
        }""", FILE)
    finally:
        pagina.close()


# barra di ritorno al menu della TV, come negli altri progetti del sito
INDIETRO = ('<a href="../?menu" data-sito="indietro" style="display:block;padding:9px 18px;background:#120d15;'
            'color:#ffd76a;font:700 14px system-ui,-apple-system,sans-serif;text-decoration:none;'
            'letter-spacing:.01em">← Tutti i progetti</a>')


# navigazione comune del sito (indietro verso il menu della TV con la cronologia, vedi nav.js)
NAV = '<script src="../nav.js"></script>'


def aggiungi_indietro(html):
    if 'data-sito="indietro"' not in html:
        m = re.search(r'<body[^>]*>', html, re.I)
        if not m:
            raise RuntimeError('<body> non trovato in index.html')
        html = html[:m.end()] + '\n' + INDIETRO + html[m.end():]
    if 'nav.js' not in html:
        m = re.search(r'<head[^>]*>', html, re.I)
        if m:
            html = html[:m.end()] + '\n' + NAV + html[m.end():]
    return html


def controlla(p, files):
    html, data = files['index.html'], files['assets/data.js']
    if 'assets/data.js' not in html or '</html>' not in html.lower():
        raise RuntimeError('index.html inatteso')
    if not data.lstrip().startswith(f"window.{p['var']}="):
        raise RuntimeError(f"data.js non inizia con window.{p['var']}=")
    vecchio = os.path.join(ROOT, p['cartella'], 'assets', 'data.js')
    if os.path.exists(vecchio) and len(data) < 0.5 * os.path.getsize(vecchio):
        raise RuntimeError(f'data.js troppo piccolo ({len(data)} byte): probabile copia vuota o parziale')


def main():
    falliti = []
    with sync_playwright() as pw:
        exe = os.environ.get('CHROMIUM_PATH')
        browser = pw.chromium.launch(**({'executable_path': exe} if exe else {}))
        for p in PROGETTI:
            try:
                files = scarica(browser, p['url'])
                controlla(p, files)
                files['index.html'] = aggiungi_indietro(files['index.html'])
                for nome, testo in files.items():
                    dest = os.path.join(ROOT, p['cartella'], nome)
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    with open(dest, 'w', encoding='utf-8', newline='') as fh:
                        fh.write(testo)
                print(f"{p['cartella']}: ok ({len(files['assets/data.js'])} byte di dati)")
            except Exception as e:
                print(f"{p['cartella']}: FALLITO, resta la copia precedente ({e})")
                falliti.append(p['cartella'])
        browser.close()
    if falliti:
        sys.exit(1)


if __name__ == '__main__':
    main()
