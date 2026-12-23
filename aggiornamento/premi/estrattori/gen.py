# estrattori generici per i premi letterari
from lib import *
import lib
_page=lib.page
def page(lang,title):
    try: return _page(lang,title)
    except FileNotFoundError: LOG.append(f'MANCA {lang}:{title}'); v=bs4.BeautifulSoup('<div></div>','lxml'); return v
from collections import Counter
HY=re.compile(r'^(year|anno|año|année|jahr|jaar|rok|år|ano|date|data|preisjahr|vuosi|årstal|award year|ceremony year|ceremony|edizione|edición)\b',re.I)
HT=re.compile(r'^(production|short story|series|original title|title|titolo|opera|ouvrage|book|novel|work|obra|titel|titre|boek|buch|libro|winning (work|entry|novel)|english title|tytuł|utwór|teos|título|novela|verk|bok|story|recipient.*work)',re.I)
HA=re.compile(r'^(author|autore|auteur|autor|writer|laur[eé]at|preisträger|poet|winner|vincitor|ganador|författare|forfatter|kirjailija|recipient|name|nome|premiado|laureado|laureate|winnaar|editor|playwright|autorzy|composer)',re.I)
HE=re.compile(r'^(publisher|casa editrice|editore|éditeur|editorial|verlag|uitgever|publicação|editora|publication|förlag|forlag|nakladatel|wydawnictwo)',re.I)
HR=re.compile(r'^(result|award|status|esito|risultato|honor|resultat)',re.I)
HC=re.compile(r'^(category|categoria|catégorie|genre|genere|typ$|type)',re.I)
WIN=re.compile(r'\b(winners?|won|win|vincitore|vincitrice|gold|lauréat|1st|medal)\b',re.I)
FC='‡†*§'
def pul(s): return re.sub(r'\s*[‡†*§#^]+\s*$','',re.sub(r'\s*\[[^\]]{1,12}\]\s*$','',s or '')).strip()
def anno(s,md=0):
    s=s or ''
    a=re.findall(r'(?:18|19|20)\d\d',s)
    if not a: return None
    return int(a[md] if len(a)>abs(md)-(md<0) else a[0])
def col(h,rx,no=()):
    for i,x in enumerate(h):
        if i in no: continue
        if x and rx.search(x.t): return i
    return None
LOG=[]
def T(p,lang,title,cat='Premio',sel=None,win='auto',m=True,cols=None,z=False,y0=None,y1=None,dy=0,fc=None,ti=None,ord_=0,note=None,md=0,prima=False):
    """sel: regex sulle intestazioni che precedono la tabella oppure indice/i; cat può essere funzione(riga, titoli)"""
    r=page(lang,title); n0=len(lib.R); k=-1; usate=0
    for t in r.select('table.wikitable'):
        k+=1
        hh=heads(t); H=' > '.join(hh)
        if ti is not None and k not in ti: continue
        if sel and not re.search(sel,H,re.I): continue
        g=grid(t)
        if len(g)<2: continue
        h=g[0]; c=dict(cols or {})
        if 'y' not in c: c['y']=col(h,HY)
        if c['y'] is None: continue
        if 't' not in c and not z: c['t']=col(h,HT,(c['y'],))
        if 'a' not in c: c['a']=col(h,HA,(c['y'],c.get('t')))
        if 'e' not in c: c['e']=col(h,HE)
        if 'r' not in c: c['r']=col(h,HR)
        if 'c' not in c: c['c']=col(h,HC)
        if z: c['t']=c['a']; c['a']=None
        if c.get('t') is None: LOG.append(f'{p}: tabella {k} senza titolo {[x.t if x else "" for x in h]}'); continue
        G=lambda row,q: row[c[q]] if c.get(q) is not None and c[q]<len(row) and row[c[q]] is not None else None
        rows=[x for x in g[1:] if G(x,'t') is not None and G(x,'y') is not None and G(x,'t') is not G(x,'y')]
        w=win
        col_=lambda x: bool(G(x,'t').bg or (G(x,'a') and G(x,'a').bg))
        if w=='auto':
            if c['r'] is not None and any(WIN.search(G(x,'r').t) for x in rows if G(x,'r')): w='res'
            else:
                q=sum(map(col_,rows)); w='col' if 0<q<len(rows)*.75 else 'all'
        usate+=1; visti=set(); ny=Counter(); cy=Counter()
        for x in rows: q_=anno(G(x,'y').t,md); ny[q_]+=1; cy[q_]+=bool(col_(x))
        for q_ in ny:
            if w=='col' and win=='auto' and not cy[q_]: LOG.append(f'{p}: tab {k} anno {q_} senza colore, {ny[q_]} righe'+(' PRESE' if ny[q_]<=2 else ''))
        for x in rows:
            y=anno(G(x,'y').t,md)
            if not y: continue
            y+=dy
            if y0 and y<y0 or y1 and y>y1: continue
            if w=='res' and not (G(x,'r') and WIN.search(G(x,'r').t) and not re.search(r'runner|short|finalist|nominee|special',G(x,'r').t,re.I)): continue
            if w=='col' and not col_(x) and not (win=='auto' and not cy[anno(G(x,'y').t,md)] and ny[anno(G(x,'y').t,md)]<=2): continue
            if w=='bold' and not (G(x,'t').b or (G(x,'a') and G(x,'a').b)): continue
            if w=='first':
                kk=(y,G(x,'c').t if G(x,'c') else '')
                if kk in visti: continue
                visti.add(kk)
            if callable(w) and not w(x,G): continue
            cc=cat(x,hh,G) if callable(cat) else (cat if cat else (G(x,'c').t if G(x,'c') else 'Premio'))
            if not cc: continue
            RI=lambda c:[pul(re.sub(r'^\W*ex[ -]?aequo\W*','',q,flags=re.I)) for q in c.raw.split('\n') if pul(re.sub(r'^\W*ex[ -]?aequo\W*$','',q,flags=re.I))] if c is not None else []
            mm=m(cc) if callable(m) else m
            a_,b_,d_=RI(G(x,'t')),RI(G(x,'a')),RI(G(x,'e'))
            if not prima and len(a_)>1 and len(a_)==len(b_) and not z:
                for i_,(q1,q2) in enumerate(zip(a_,b_)): add(p,y,cc,q1,q2,d_[i_] if len(d_)==len(a_) else (d_[0] if len(d_)==1 else ''),lkk(G(x,'t').e,q1),lang,mm,note(x,G) if note else '',z)
                continue
            tt=pul(RI(G(x,'t'))[0]) if prima and RI(G(x,'t')) else pul(G(x,'t').t); au=pul(G(x,'a').t) if G(x,'a') else ''; ed=pul(G(x,'e').t) if G(x,'e') else ''
            add(p,y,cc,tt,au,ed,G(x,'t').l if not re.match(r'\(?en\b',G(x,'t').t) else None,lang,mm,note(x,G) if note else '',z)
    n=lib.R[n0:]; esito(p,title,n,usate)
def COMB(p,lang,title,cat,ti=(0,),win='all',ordine='at',y=0,ed=False,sep=None,m=None,skip=None):
    """tabelle con una colonna per categoria e celle «Autore, Titolo»; cat = {colonna: categoria}"""
    r=page(lang,title); n0=len(lib.R)
    for i,t in enumerate(r.select('table.wikitable')):
        if i not in ti: continue
        for w in grid(t)[1:]:
            a=anno(w[y].t) if w[y] is not None else None
            if not a: continue
            for k,c in cat.items():
                if k>=len(w) or w[k] is None: continue
                x=w[k]
                if win=='col' and not x.bg: continue
                if win=='bold' and not x.b: continue
                for q in (x.raw.split('\n') if sep is None else [x.t] if sep==1 else re.split(sep,x.raw)):
                    q=pul(q.strip())
                    if not q or re.fullmatch(r'[-–—]+|(no|not) .*award.*',q,re.I) or skip and re.search(skip,q): continue
                    e_=''
                    if ordine=='ta': mm=re.match(r'^(.+) (?:by|di) (.+?)$',q); au,tt=(mm[2],mm[1]) if mm else ('',q)
                    else:
                        i_=[one(z) for z in corsivo(x.e) if one(z) in q]; 
                        if i_ and q.find(i_[0])>2: kk=q.find(i_[0]); au,tt=re.sub(r'[\s,:–-]+$','',q[:kk]),q[kk:]
                        else: mm=re.match(r'^(.+?)(?:, | [-–] |: )(.+)$',q); au,tt=(mm[1],mm[2]) if mm else ('',q)
                    if ed:
                        mm=re.match(r'^(.+?)\s*\(([^()]+)\)$',tt)
                        if mm: tt,e_=mm[1],mm[2]
                    add(p,a,c,tt,au,e_,lkk(x.e,tt),lang,(m(c) if m else True))
    esito(p,title,lib.R[n0:])
def lkk(e,t):
    for a in e.select('a[href]'):
        if one(a) and (one(a) in t or t in one(a)) and len(one(a))>.6*len(t): return link(bs4.BeautifulSoup(str(a),'lxml'))
    return None
def esito(p,title,n,usate=''):
    ys=Counter(r['y'] for r in n if r['m']); 
    LOG.append(f"{p:12s} {title[:40]:40s} n={len(n)} main={sum(ys.values())} anni={len(ys)} {min(ys or [0])}-{max(ys or [0])} max/anno={max(ys.values() or [0])} tab={usate} cat={len({r['c'] for r in n})}")
    for r in ([n[0],n[len(n)//2],n[-1]] if n else []): LOG.append(f"      {r['y']} | {r['c'][:30]} | {r['t'][:60]} | {r['au'][:45]} | {r['ed'][:25]}")
def blocchi(r):
    """scorre la pagina in ordine: (titoli correnti, elemento li/p/dt)"""
    st=[]; 
    for e in r.find_all(['h2','h3','h4','h5','li','p','dt','dd']):
        if e.name[0]=='h' and e.name[1:].isdigit():
            n=int(e.name[1]); st=[s for s in st if s[0]<n]+[(n,txt(e))]; continue
        s=txt(e)
        if e.name in('p','dt') and re.fullmatch(r'\W*(?:19|20)\d\d\W*(?:\([^)]*\))?|(?:Edizione|Anno) (?:19|20)\d\d',s) and not e.find_parent('li'):
            st=[x for x in st if x[0]<8]+[(8,re.sub(r'^\D+','',s))]; continue
        yield [s[1] for s in st],e
SEPA=re.compile(r'\s+(?:per|pour|for|voor|för|por|za|z|avec)\s+|\s*[:,–—-]\s+|\s+[–—-]\s*|:\s*')
def riga(e,lang,ordine='at'):
    """da un li: (autore,titolo,editore,link). ordine at = autore poi titolo, ta = titolo poi autore"""
    s=one(e) if not isinstance(e,str) else e
    return s
def corsivo(e):
    i=[x for x in e.find_all(['i','em']) if len(txt(x))>1 and not re.fullmatch(r'ex[ -]?aequo|e|et|and|ex|ndr',txt(x),re.I)]
    return i
def L(p,lang,title,cat='Premio',sel=None,ordine='at',m=True,rx=None,yrx=r'^\W*((?:19|20)\d\d)(?:[/-]\d{2,4})?\s*[:.,–—)-]*\s*',ycap=False,y0=None,y1=None,dy=0,z=False,skip=None,el=('li',),tag=None,fine=None):
    r=page(lang,title); n0=len(lib.R); 
    for H,e in blocchi(r):
        if e.name not in el or e.find_parent('table'): continue
        hs=' > '.join(H)
        if sel and not re.search(sel,hs,re.I): continue
        # niente liste annidate nel testo del padre
        import copy
        par=e.find_parent('li')
        sub=e.find_all(['ul','dl'])
        if sub:
            e=copy.copy(e)
            for u in e.find_all(['ul','dl']): u.decompose()
        s=one(e)
        m0=re.match(yrx,s)
        if m0 and not ycap: y=int(m0[1]); s=s[m0.end():]
        else:
            y=None
            q=par
            while q is not None and not y:
                mp=re.match(yrx,one(q)); y=int(mp[1]) if mp else None; q=q.find_parent('li')
            if not y:
                for h in reversed(H):
                    if re.search(r'^\W*(?:Vincitor[ei]|Anno|Edizione|Winners|Preisträger|Laureaci|Albo)?\s*(19|20)\d\d\b(?!\s*[-–/]\s*(?:\d\d|oggi|pres))',h): y=anno(h); break
        if not y or not s: continue
        y+=dy
        if y0 and y<y0 or y1 and y>y1: continue
        if skip and re.search(skip,s,re.I): continue
        lib.PAR0=str(y); lib.PAR=(re.sub(r'^\W*(?:19|20)\d\d\W*','',txt(par)).split('\n')[0] if par is not None else '')
        if par is not None:
            lib.PAR=txt(par).split('\n')[0]
        cc=cat(s,H) if callable(cat) else cat
        if not cc: continue
        if isinstance(cc,tuple): cc,s=cc
        for x in rx(e,s) if rx else auto(e,s,ordine,z):
            mm=m(cc) if callable(m) else m
            add(p,y,cc,x[1],x[0],x[2] if len(x)>2 else '',x[3] if len(x)>3 else None,lang,mm,x[4] if len(x)>4 else '',z)
    esito(p,title,lib.R[n0:])
def auto(e,s,ordine,z):
    if z: return [('',re.sub(r'\s*\([^)]*\)|\s*\[[^\]]*\]','',re.split(r'\s+(?:for|per|pour|voor|für)\s+|[;:,]\s|\s[–—-]\s',s)[0]),'',link(e))]
    it=corsivo(e); out=[]
    if it and ordine in('at','ta'):
        i=it[0]; t=one(i); k=s.find(t)
        if k>=0:
            pre=s[:k]; post=s[k+len(t):]
            # corsivo spezzato
            if len(it)>1 and re.fullmatch(r'[\s:.,]*',s[k+len(t):s.find(one(it[1]),k+len(t))] or 'x'):
                f=s.find(one(it[1]),k)+len(one(it[1])); t=s[k:f]; post=s[f:]
            ll=None
            a=i.find('a') or i.find_parent('a')
            if a:
                class Q:
                    pass
                ll=link(i) if i.find('a') else link(i.find_parent('a').parent)
            ed=''; q=re.match(r'^[^\w(]*\(([^()]{2,50})\)',post) or re.match(r'^[»”"]?\s*[,–-]\s*([^,;(–-]{2,40})',post)
            if ordine=='ta':
                au=re.sub(r'^\s*[»”"]?\s*(?:di|de|by|par|von|av|,|–|-|:)?\s*','',post); au=re.split(r'\s*[(;]|,\s(?=[A-ZÉ][\w. ]+(?:Press|Verlag|Books)?$)',au)[0]; return [(au,t,'',ll)]
            if q and not re.search(r'\d{4}|trad|ex ae',q[1]): ed=q[1]
            au=re.sub(r'\s*\((?:[^()]*)\)','',pre); au=re.sub(r'\s*(?:,|:|–|—|-|«|“|"|\bcon|\bper|\bpour|\bfor|\bvoor|\bför|\bpor|\bza [\w ]+)+\s*$','',au).strip(' ,:–-«“"')
            return [(au,t,ed,ll)]
    q=re.split(r'\s+(?:per|pour|for|voor|för|por)\s+|:\s+|\s+[–—-]\s+|,\s+',s,maxsplit=1)
    if len(q)<2: return []
    a,b=q if ordine=='at' else q[::-1]
    mm=re.match(r'^(.*?)\s*\(([^()]{2,50})\)\W*$',b); ed=''
    if mm and not re.search(r'\d{4}|ex ae',mm[2]): b,ed=mm[1],mm[2]
    return [(re.sub(r'\s*\([^()]*\)','',a),b,ed,None)]
PERS=re.compile(r"^[A-ZÀ-Ž][\w.'’-]*(?: (?:de|di|da|del|della|van|von|e|la|le|El|d'|al)?\s*[A-ZÀ-Ž][\w.'’-]*){1,4}$")
def persone(*ps):
    for r in lib.R:
        if r['p'] in ps and not r['au'] and not r['z']:
            r['t']=re.sub(r'\s*\([^)]*\)$','',r['t'])
            if PERS.match(r['t']): r['z']=1
def mano(p,y,pz,*v,**k):
    """correzione a mano: sostituisce la riga che contiene pz con una o più righe"""
    i=[j for j,r in enumerate(lib.R) if r['p']==p and r['y']==y and (pz in r['t'] or pz in r['au'])]
    if not i: LOG.append(f'!! mano senza riga: {p} {y} {pz}'); return
    r=lib.R.pop(i[0])
    for d in (v or ([k] if k else [])): 
        n={**r,'l':None if 't' in d else r['l'],**d}; lib.R.insert(i[0],n)
def togli(f): lib.R[:]=[r for r in lib.R if not f(r)]
def fine(f):
    json.dump(lib.R,open(CART+f,'w'),ensure_ascii=False,indent=0); print('\n'.join(LOG)); print(len(lib.R))
