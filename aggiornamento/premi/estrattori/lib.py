# funzioni comuni: pagine (scaricate quando servono), tabelle, vincitori
import bs4,re,os,html,json
from urllib.parse import unquote
from scarica import QUI,CART,H,ANNO,wiki,sito
def page(lang,title):
    p=wiki(lang,title)
    s=bs4.BeautifulSoup(open(p).read(),'lxml')
    r=max(s.select('.mw-parser-output'),key=lambda x:len(x.get_text()))
    for x in r.select('sup.reference,style,script,.mw-editsection,.noprint,sup.noprint,.sortkey,span[style*="display:none"],.mw-ref,.need_ref_tag,.indicateur-langue,.reference-cadre,small.cachelinks,.navbox,.reflist,.references,.thumb,figure,.flagicon'): x.decompose()
    for x in r.select('br'): x.replace_with('\n')
    r.lang=lang
    return r
def txt(e):
    t=e if isinstance(e,str) else e.get_text()
    t=t.replace('\xa0',' ').replace('\u200b','').replace('\u200e','').replace('\ufeff','')
    t=re.sub(r'\[\s*(\d+|[a-z]|note \d+|nota \d+|N \d+|A \d+|Note \d+)\s*\]','',t)
    t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\s*\n\s*','\n',t).strip()
    t=re.sub(r'\s+([,;:.)])',r'\1',t); t=re.sub(r'\(\s+','(',t)
    return t
def one(e): return re.sub(r'\s*\n\s*',', ',txt(e)).strip(' ,')
def link(e):
    """prima voce Wikipedia collegata nella cella"""
    if isinstance(e,str): return None
    for a in e.select('a[href]'):
        m=re.match(r'https://(\w+)\.wikipedia\.org/wiki/([^#?]+)(\?.*)?',a['href'])
        if not m or 'redlink' in (m[3] or ''): continue
        h=unquote(m[2]).replace('_',' ')
        if re.match(r'(File|Datei|Fichier|Special|Help|Hilfe|Spezial|Wikipedia|Fil|Bestand|Ficheiro|Plik|Tiedosto|Aiuto|Archivo)\s*:',h): continue
        return h
    return None
class C: # cella
    def __init__(s,e): s.e=e; s.t=one(e); s.raw=txt(e); s.l=link(e); s.b=bool(e.find(['b','strong'])) or 'font-weight' in (e.get('style')or''); s.bg=(re.search(r'background(?:-color)?\s*:\s*([^;]+)',(e.get('style')or''))or[None,''])[1].strip().lower() or (e.get('bgcolor')or'').lower(); s.h=e.name=='th'
    def __repr__(s): return s.t
def grid(t):
    out=[];span={}
    for tr in [r for r in t.find_all('tr') if r.find_parent('table') is t]:
        row=[];ci=0
        cells=[c for c in tr.find_all(['td','th'],recursive=False)]
        trbg=(re.search(r'background(?:-color)?\s*:\s*([^;]+)',(tr.get('style')or''))or[None,''])[1].strip().lower() or (tr.get('bgcolor') or '').lower()
        it=iter(cells)
        while True:
            if ci in span:
                c,n=span[ci]; row.append(c); 
                if n<=1: del span[ci]
                else: span[ci]=(c,n-1)
                ci+=1; continue
            e=next(it,None)
            if e is None:
                if any(k>ci for k in span): row.append(None); ci+=1; continue
                break
            c=C(e); c.bg=c.bg or trbg; c.trbg=trbg
            def n(k):
                m=re.match(r'\d+',e.get(k) or '1'); return int(m[0]) if m else 1
            for k in range(min(n('colspan'),30)):
                row.append(c)
                if n('rowspan')>1: span[ci]=(c,n('rowspan')-1)
                ci+=1
        if row: out.append(row)
    return out
def heads(t):
    o={}
    for l in ('h2','h3','h4'):
        h=t.find_previous(l)
        if h: o[l]=(txt(h),h.sourceline or 0,h)
    # tieni solo quelli gerarchicamente validi
    r=[]
    h=t.find_previous(['h2','h3','h4','h5'])
    lev=9
    while h is not None:
        n=int(h.name[1])
        if n<lev: r.insert(0,txt(h)); lev=n
        if n==2: break
        h=h.find_previous(['h2','h3','h4','h5'])
    return r
def yr(s):
    m=re.search(r'(19|20)\d\d',s or ''); return int(m[0]) if m else None
R=[]
def add(p,y,cat,t,au='',ed='',l=None,lang='en',main=False,n='',persona=False):
    t=re.sub(r'^[„“"«\s]+|[”“"»\s]+$','',t or '').strip(' ,*†‡') if not re.search(r'["“”«»„].+["“”«»]',(t or '')[1:-1]) else (t or '').strip()
    if not y or not t or re.fullmatch(r'[-–—−/?.]*|n/?a|—? ?N/a|not awarded|no award.*|nicht vergeben|keine.*|non assegnato|not given|none|TBA|kein(e)? Preis.*|ei jaettu|ikke uddelt',t,re.I): return
    R.append(dict(p=p,y=int(y),c=cat,t=t,au=(au or '').strip(' ,–-'),ed=(ed or '').strip(' ,–-'),l=(lang+':'+l) if l else None,m=1 if main else 0,n=n,z=1 if persona else 0))
def tabs(r): return [t for t in r.select('table.wikitable')]
def dump(lang,title,mx=60,start=0):
    r=page(lang,title); print(txt(r)[start:start+mx])
