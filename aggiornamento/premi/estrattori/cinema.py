# cinema: un premio può avere una pagina per categoria; nelle tabelle il vincitore è la riga colorata o in grassetto
from lib import *
import lib
import cinema_categorie as nomicat
from collections import Counter,defaultdict
HANNO=re.compile(r'^\W*(year\d*|nr|anno|année|año|jahr|ceremony|edition|edizione|date|award year|film year|season)\b',re.I)
HORIG=re.compile(r'^(original|native|titolo originale|titre original|título original|originaltitel|(?:chinese|korean|hebrew|polish|swedish|danish|norwegian|dutch|icelandic|czech|german|french|spanish|italian|japanese|persian|turkish|hungarian|finnish) title|title in )',re.I)
HFILM=re.compile(r"^(\W*winning )?(english[ -]?(language )?(title|name)|film(?! industry)|movie|motion picture|title|picture|work(?! awarded)|production(?! design)|titolo|titre|título|película|nominated film|winning film|winner film|film ?\(s\)|short|documentary|feature|project|program|show|songs? from film|international title|transl|nominated work)",re.I)
HPERS=re.compile(r"^(\W*winner\W*(and|/|\()|winner|nominee|name|recipient|director|actor|actress|performer|composer|screen?writer|writer|cinematographer|editor|producer|designer|art director|artist|costume|laur[ée]at|r[ée]alisat|regista|vincitor|attore|attrice|autore|regie|preistr|ganador|director|honoree|awardee|filmmaker|candidate|person|laureate|cast|musician|singer|lyricist|sound|make-?up|hair|vfx|visual|photographer|choreographer|crew|supervisor|casting|stunt|supervis|animator|studio|company|production co|songwriter|music|score|dop\b|star|presenter|male|female|premiat|sceneggiat|director of photo|production design|interior dec|set dec|stage design|cameram|best act|scriptwriter|screen ?play|script|recording|creator|lighting|awarded artist|author)",re.I)
HCANZ=re.compile(r'^(song|canzone|chanson|canción|musical moment|scene)',re.I)
HRES=re.compile(r'^(result|status|outcome|esito)',re.I)
SALTA=re.compile(r'multiple (wins|nomin|win|awards)|superlativ|most (wins|nomin|awards)|record|statistic|age |oldest|youngest|by (country|nation|studio|age)|posthum|see also|consecutive|triple crown|multiple|notes|milestone|ranking|submission|shortlist|juror|jury (president|member)|facts|number of|leading (countr|wins)|trivia|ganadores múltiples|plus de|más premi',re.I)
VUOTO=re.compile(r"^\W*$|^(n/?a|none|no (award|winner|nominee|prize|film|ceremon)\b.*|not (awarded|given|presented|held)\b.*|award not\b.*|non (assegnato|attribué|décerné).*|desierto|no (se )?(entreg|otorg|conced).*|cancel.*|tba|tbd|unknown|various|to be .*|did not .*|vacant|—|discontinued.*)$",re.I)
LOG=[]; ANNITXT=[]
def pulisci(s):
    s=re.sub(r'\s*[‡†*§#^°◊∞♦♥✓✔♂♀⚥±≈≠●]+\s*',' ',s or ''); s=re.sub(r'\s*\[[^\]]{1,14}\]','',s); s=re.sub(r'\s*\((tie|ex[ -]?aequo|winner|posthumous(ly)?|won|tied|posthumous award|declined)\)|^\s*(ex[ -]?aequo|tie)\s*[:–-]\s*','',s,flags=re.I); return re.sub(r'\s+',' ',s).strip(' ,;–-')
def nomi(c):
    """persone in una cella: una per riga, senza note"""
    if c is None: return ''
    v=[pulisci(x) for x in c.raw.split('\n')]; v=[x for x in v if x and not VUOTO.match(x)]
    s=', '.join(dict.fromkeys(v)); s=re.sub(r',\s*(and|&|e|et|y|und)\b',r' \1',s); s=re.sub(r'\b(and|&),\s*',r'\1 ',s); s=re.sub(r'\s+(for|per|pour) ".*$','',s)
    return re.sub(r'\s*\((director|producer|producers|directors|writer|writers|screenplay|story|p|d|w|co-director|animator)[^()]*\)','',s,flags=re.I).strip(' ,')
def anni(s,ultimo=False):
    s=re.sub(r'\b(?:19|20)\d0s\b','',s or ''); a=re.findall(r'(?<!\d)(?:19|20)\d\d(?!\d)',s or '')
    if not a: return None
    m=re.search(r'((?:19|20)\d\d)\s*[/–-]\s*(\d\d)(?!\d)',s)
    if m and ultimo: return int(m[1][:2]+m[2]) if int(m[2])>int(m[1][2:]) else int(m[1])+1
    return int(a[-1] if ultimo else a[0])
# anno della cerimonia: molte pagine indicano l'anno dei film. Si ricava dal numero dell'edizione, quando c'è
ORD=dict(bafta=1947,globe=1943,cesar=1975,goya=1986,sag=1994,dga=1948,pga=1989,wga=1948,criticschoice=1995,razzie=1980,nsfc=1966,japanacademy=1977,leonececo=1993,spirit=1985)
PIU1={'spirit','ace','asc','cas','ves','scripter','lfcc','goldeneagle','mainichi','blueribbon','hkfcs','sncritica','baviera','bafta','globe','sag','dga','pga','wga','criticschoice','nsfc','leonececo','razzie'}
CASI=dict(oscar={1:1929,2:1930,3:1930,4:1931,5:1932,6:1934},bafta={1:1949,2:1949},saturn={45:2019,46:2021,47:2022,50:2022,51:2024,52:2025,53:2026},
          aacta={1:2012,2:2013,3:2014,4:2015,13:2024,14:2025,15:2026})
def cerimonia(p,t,ultimo=False,dy=0):
    y=anni(t,ultimo); m=re.search(r'\b(\d{1,3}) ?(?:st|nd|rd|th|ª|º|a|e|ème)\b',t or ''); n=int(m[1]) if m else None
    if not y: return None
    if p=='satellite': return y+(y<2005 or y>2012) # fino al 2004 e dal 2013 si consegna l'anno dopo
    if n:
        if p in('csa','genie'): return 2012+n if 'Screen' in t else 1980+n if 'Genie' in t and n>=19 else y
        if p=='ifta': return 2002+n if n<4 else 2003+n if n<16 else 2004+n
        if p=='aacta' and y<2011: return anni(t,True)
        if n in CASI.get(p,{}): return CASI[p][n]
        if p=='oscar': return 1928+n
        if p=='efa': return 1987+n if n<38 else 1988+n
        if p=='hkfa': return 1981+n if n<40 else 1982+n
        if p=='magritte': return 2010+n if n<11 else 2011+n
        if p in ORD: return ORD[p]+n
    if p=='goya' and y==1986: return 1987
    if p=='razzie' and re.search('(march|april|february) \\d',t,re.I): return y
    if p=='saturn' or p=='guldbagge': return anni(t,True)+(0 if p=='guldbagge' and re.search(r'\d[/–-]\d',t) else 1)
    if p=='annie': return y+(y>=2002)
    if p=='rooster': return max(int(z) for z in re.findall(r'(?:19|20)\d\d',t))
    if p=='jussi': return anni(t,True)+(0 if re.search(r'\d[/–-]\d',t) else 1)
    if p=='oscar':
        z=anni(t,True)
        return {1928:1929,1933:1934}.get(z,z) if re.search(r'\d[/–-]\d',t) else z+(z<2009)
    return y+dy+(p in PIU1)
def F(p,lang,title,cat,m=0,win='auto',dy=0,pers=False,sel=None,salta=None,col=None,ultimo=False,y0=None,orig=False,yf=None,piu_=False):
    """una pagina di categoria. win: auto, tutte, colore, grassetto. pers=True: il premio va a una persona, non a un film"""
    r=page(lang,title); n0=len(lib.R); usate=0
    for t in r.select('table.wikitable, table.sortable'):
        H=' > '.join(heads(t))
        if SALTA.search(H.split(' > ')[-1] if H else '') or salta and re.search(salta,H,re.I): continue
        if sel and not re.search(sel,H,re.I): continue
        g=grid(t)
        if len(g)<2: continue
        k=0
        while k<min(3,len(g)-1) and (len({id(c) for c in g[k] if c})<2 or not any(c and HANNO.match(c.t) for c in g[k])): k+=1
        h=g[k]; q=dict(col or {})
        def cerca(rx,no=()): return next((i for i,c in enumerate(h) if c and i not in no and rx.search(c.t)),None)
        if 'y' not in q:
            z=[i for i,c in enumerate(h) if c and HANNO.match(c.t)] # se c'è anche l'edizione, vale la colonna con l'anno
            q['y']=next((i for i in z if any(i<len(x) and x[i] and anni(x[i].t) for x in g[k+1:k+6])),z[0] if z else None)
        if q['y'] is None: continue
        if 'o' not in q: q['o']=cerca(HORIG,(q['y'],))
        if 'f' not in q: q['f']=cerca(HFILM,(q['y'],q['o']))
        if q['f'] is None: q['f'],q['o']=q['o'],None
        if 's' not in q: q['s']=cerca(HCANZ,(q['y'],q['o'],q['f']))
        if 'a' not in q: q['a']=cerca(HPERS,(q['y'],q['o'],q['f'],q['s']))
        if q['f'] is None and q['a'] is not None and re.match(r'^(winners?( and nominees?)?|nominees?|name)\W*(\(s\))?$',h[q['a']].t,re.I): # «Winner | Director(s)»: il vincitore è il film
            b=next((i for i,c in enumerate(h) if c and i not in (q['y'],q['a']) and re.match('(director|writer|cinematograph|editor|designer|producer|composer|cast)',c.t,re.I)),None)
            if b is not None: q['f'],q['a']=q['a'],b
        if q['a'] is not None and q['f'] is not None and q['f']!=q['a'] and HORIG.search(h[q['f']].t) and re.match(r'^winners?( and nominees?)?\W*$',h[q['a']].t,re.I): # «Winner and nominees | Original title | Director»: la prima colonna è il titolo inglese
            b=cerca(HPERS,(q['y'],q['f'],q['a']))
            if b is not None: q['o'],q['f'],q['a']=q['f'],q['a'],b
        if 'r' not in q: q['r']=cerca(HRES,(q['y'],))
        if q['f'] is None and q['a'] is None: LOG.append(f'{p}: {title}: colonne {[c.t[:14] if c else "-" for c in h]}'); continue
        G=lambda x,j: x[q[j]] if q.get(j) is not None and q[j]<len(x) else None
        princ='f' if q['f'] is not None else 'a'
        def buona(x):
            c,d=G(x,princ),G(x,'y')
            if c is None or d is None or c is d or not anni(d.t): return False
            v=[z for z in x if z is not None and z is not d]
            return not(len(v)>1 and len({id(z) for z in v})==1) and not (len({id(z) for z in v})>1 and all(z.h for z in v)) # via righe di sezione e intestazioni ripetute
        righe=[x for x in g[k+1:] if buona(x)]
        ruolo=cerca(re.compile('^(role|character)',re.I))
        if ruolo is not None and q['f'] is not None: # in qualche tabella le intestazioni «Role» e «Film» sono scambiate: il titolo del film è in corsivo
            cors=lambda j: sum(bool(x[j].e.find('i')) for x in righe if j<len(x) and x[j])
            if cors(ruolo)>.6*len(righe) and cors(q['f'])<.2*len(righe) and sum(bool(x[ruolo].l) for x in righe if ruolo<len(x) and x[ruolo])>.5*len(righe): q['f']=ruolo
        if not righe: continue
        usate+=1
        val=lambda x:[c for j in('f','a','o') for c in [G(x,j)] if c is not None and c is not G(x,'y')]
        colo=lambda x: any(c.bg and not re.search(r'^(#?f[0-9a-f]f[0-9a-f]f[0-9a-f]|white|none|transparent|#?fff|#?eaecf0|#?f8f9fa)$',c.bg,re.I) for c in val(x)); gra=lambda x: any(c.b for c in val(x))
        seg=lambda x: any(re.search('[‡†*#§]',c.t) for c in val(x))
        w=win
        esi=lambda x: bool(G(x,'r') and re.search(r'\bwon\b|winner|vinc|gagn|ganad',G(x,'r').t,re.I))
        prova=dict(esito=esi,colore=colo,grassetto=gra,segno=seg,tutte=lambda x:True)
        ny=len({anni(G(x,'y').t) for x in righe})
        if w=='auto':
            val_=[]
            for w in ('esito','colore','grassetto','segno'):
                hit=[x for x in righe if prova[w](x)]; nn=len({anni(G(x,'y').t) for x in hit})
                if (nn>=ny*.7 or nn and nn==ny-1) and len(hit)<max(len(righe)*.85,ny*1.01) and len(hit)<=nn*(9 if piu_ else 3.4) and len(righe)>ny: val_.append((-(nn>=ny*.9),len(hit),w)); 
                if w=='esito' and val_: break
            if val_: w=min(val_,key=lambda z:z[:2])[2]
            else:
                w='tutte'
                if len(righe)>ny*2.2 and not piu_: LOG.append(f'{p}: {title}: {len(righe)} righe per {ny} anni senza vincitore marcato [{H[-60:]}]'); w=None
        # anno per anno: le righe segnate, oppure l'unica riga dell'anno
        per=defaultdict(list)
        for x in righe: per[anni(G(x,'y').t)].append(x)
        misto=lambda z: any(0<sum(map(prova[z],v))<len(v) and sum(map(prova[z],v))<4 for v in per.values())
        if w=='tutte' and win=='auto' and not piu_ and misto('colore'): w='colore'
        if w is None:
            w=next((z for z in ('colore','grassetto') if any(0<sum(map(prova[z],v))<len(v) and sum(map(prova[z],v))<4 for v in per.values())),None)
            if w is None: continue
            LOG.pop()
        buone=righe if w=='tutte' else [x for v in per.values() for x in v if prova[w](x) or len(v)==1 and w!='esito']
        for x in righe:
            if not any(x is z for z in buone): continue
            ANNITXT.append((p,G(x,'y').t[:40]))
            y=yf(G(x,'y').t) if yf else cerimonia(p,G(x,'y').t,ultimo,dy)
            if not y: continue
            if y0 and y<y0: continue
            f,a,o,s=G(x,'f'),G(x,'a'),G(x,'o'),G(x,'s')
            if o is not None and (f is None or VUOTO.match(pulisci(f.t))) and not VUOTO.match(pulisci(o.t)): f=o # manca il titolo inglese: vale l'originale
            ti=pulisci(f.t) if f is not None else ''; au=nomi(a)
            if o is not None and o is not f and orig and pulisci(o.t) and not re.search('[\u0370-\u1fff\u3040-\u9fff\uac00-\ud7ff]',o.t): ti=pulisci(o.t)
            if VUOTO.match(ti): ti=''
            if pers or not ti:
                if not au: continue
                if ti and pers!='sempre': pass
                else: add(p,y,cat,au,'','',a.l if a is not None else None,lang,m,'',True); continue
            n=''
            if s is not None and s is not f and not VUOTO.match(s.t): n='canzone «'+re.sub(r'[“”"«»]','',pulisci(s.t.split(', ')[0]))+'»'
            tt=[pulisci(z) for z in f.raw.split('\n')] if o is None or not orig else [ti]; tt=[z for z in tt if z and not VUOTO.match(z)]
            if len(tt)>1 and (a is not None or len(tt)>3): n=(n+'; ' if n else '')+'anche per '+', '.join('«'+z.strip(' ,')+'»' for z in tt[1:5]); tt=tt[:1]
            for z in tt: add(p,y,cat,z,au,'',lk(f,z),lang,m,n)
    n=lib.R[n0:]; ys=Counter(r['y'] for r in n)
    LOG.append(f"{p:12s}|{title[:60]:60s}|n={len(n)} anni={len(ys)} {min(ys or [0])}-{max(ys or [0])} max={max(ys.values() or [0])} tab={usate}"+(f" es: {n[-1]['y']} {n[-1]['t'][:30]} / {n[-1]['au'][:30]}" if n else ''))
    return n
def lk(c,t):
    for a in c.e.select('a[href]'):
        z=one(a)
        if z and (z in t or t in z): return link(bs4.BeautifulSoup(str(a),'lxml'))
    return None

FINE=re.compile(r"^(note|notes|voci correlate|see also|references|collegamenti|external|altri progetti|bibliografia|attori pluri|attrici pluri|registi pluri|.*plur|superlat|multiple|record|voir aussi|liens|notes et|véase|enlaces|referencias|weblinks|einzelnachweise|siehe|primati|statist|most |storia|history|histoire|historia|geschichte|indice|contents|sommaire|índice)",re.I)
ANNOR=re.compile(r"^\W*(\d+\s*ª?\s*(?:edizione|ed\.)?\s*[-–(:]*\s*)?((?:19|20)\d\d(?:\s*[/–-]\s*(?:(?:19|20)\d\d|\d\d)(?!\d))?)\)?\s*(?:\([^)]{0,40}\))?\s*[:–—-]*\s*")
def L(p,lang,title,cat,m=0,dy=0,pers=False,sez=None,salta=None,canz=False,tutte=False,ultimo=False,y0=None,yf=None,prima=False,film_primo=False,storia=False):
    """pagina a elenco: anno e vincitore, coi candidati eventuali negli elenchi annidati (vincitore in grassetto o nella riga dell'anno)"""
    r=page(lang,title); n0=len(lib.R); y=None; gruppi=[]; liv=[(2,'')]; attivo=sez is None; attuale=None
    for x in r.select('.toc,#toc'): x.decompose()
    for e in r.find_all(['h2','h3','h4','h5','dt','p','li','b']):
        if e.name[0]=='h':
            t=txt(e); k=int(e.name[1])
            liv=[z for z in liv if z[0]<k]+[(k,t)]
            tt=[z[1] for z in liv if z[1]]
            attivo=not any(FINE.match(z) and not (storia and re.match('stor|hist',z,re.I)) for z in tt) and (not sez or any(re.search(sez,z,re.I) for z in tt)) and not (salta and any(re.search(salta,z,re.I) for z in tt))
            z=ANNOR.match(t); y=(yf(t) if yf else cerimonia(p,t,ultimo,dy)) if z and len(t)<30 and not re.search(r'\d{4}\s*[/–-]+\s*\d{4}|\d0s|anni',t) else None; attuale=None
            if y is None:
                su=next((q for q in reversed(tt[:-1]) if ANNOR.match(q) and len(q)<30 and not re.search(r'\d{4}\s*[/–-]+\s*\d{4}|\d0s|anni',q)),None)
                if su: y=yf(su) if yf else cerimonia(p,su,ultimo,dy)
            continue
        if not attivo or e.find_parent('table'): continue
        if e.name in('dt','p','b'):
            t=txt(e)
            if e.name=='b' and e.find_parent('li'): continue
            z=ANNOR.match(t)
            if z and len(t)<34 and not re.search(r'\d{4}\s*[/–-]\s*\d{4}',t): y=yf(t) if yf else cerimonia(p,t,ultimo,dy); attuale=None
            continue
        own=bs4.BeautifulSoup(str(e),'lxml').find('li')
        for u in own.find_all(['ul','ol','dl']): u.decompose()
        t=one(own); z=None if tutte and own.find('i') and t.startswith(one(own.find('i'))) else ANNOR.match(t)
        if z and not (e.find_parent('li') and attuale is not None):
            y=yf(t[:z.end()]) if yf else cerimonia(p,t[:z.end()+14],ultimo,dy); attuale=[y,own if len(t)>z.end()+1 else None,[],e]; gruppi.append(attuale); continue
        if attuale is not None and attuale[3] in e.parents: attuale[2].append(own); continue
        if attuale is not None and attuale[1] is None and not attuale[2] or attuale is not None and attuale[3] is None and attuale[0]==y: attuale[2].append(own); attuale[3]=attuale[3] if attuale[3] is None else None; continue
        if y: attuale=[y,None,[own],None]; gruppi.append(attuale)
    gb=sum(any(x.find(['b','strong']) for x in g[2]) for g in gruppi if g[1] is None and g[2]); gn=sum(1 for g in gruppi if g[1] is None and g[2]); strani=0
    for y,own,sub,_ in gruppi:
        if not y or y0 and y<y0: continue
        if own is not None: V=[own]
        else:
            V=[x for x in sub if x.find(['b','strong'])] if gb>=gn*.5 and not tutte else sub if tutte or not prima and gn and sum(len(g[2]) for g in gruppi if g[1] is None)<=gn*2 else sub[:1] if prima else []
            if sub and not V: strani+=1
        for v in V: voce(p,y,cat,v,lang,m,pers,canz,film_primo,own is not None)
    n=lib.R[n0:]; ys=Counter(r['y'] for r in n)
    LOG.append(f"{p:12s}|{title[:60]:60s}|n={len(n)} anni={len(ys)} {min(ys or [0])}-{max(ys or [0])} max={max(ys.values() or [0])} elenco"+(f' SENZA={strani}' if strani else '')+(f" es: {n[-1]['y']} {n[-1]['t'][:30]} / {n[-1]['au'][:30]}" if n else ''))
    return n
def voce(p,y,cat,v,lang,m,pers,canz,film_primo,testa):
    h=v.decode_contents()
    h=re.sub(r"(?:<i[^>]*>)?\s*\(\s*(?:<i[^>]*>)?\s*ex[ -]?(?:æ|ae)quo\s*(?:</i>)?\s*\)\s*(?:</i>)?",' ',h,flags=re.I)
    pezzi=[]
    for z in re.split(r"(?:<i[^>]*>)?\s*ex[ -]?(?:æ|ae)quo\s*(?:</i>)?|<br/?>|(?<=</i>)\s*\n\s*",h,flags=re.I):
        if pezzi and ('<i' not in pezzi[-1] or '<i' not in z): pezzi[-1]+=' \n '+z # ogni pezzo deve avere il suo titolo
        else: pezzi.append(z)
    for pezzo in pezzi:
        s=bs4.BeautifulSoup('<div>'+pezzo+'</div>','lxml').div
        if s is None: continue
        t=one(s)
        if testa: t=t[ANNOR.match(t).end():] if ANNOR.match(t) else t
        if VUOTO.match(t): continue
        I=[]
        for i in s.find_all('i'):
            if i.find_parent('i'): continue
            z=pulisci(one(i))
            if not z or re.match(r'^(ex|regia|di|e|and|winner)$',z,re.I): continue
            prec=''.join(str(q) if isinstance(q,str) else q.get_text() for q in list(i.previous_siblings)[:1])
            I.append((z,bs4.BeautifulSoup(str(i.parent if i.parent.name=='a' else i),'lxml'),bool(I) and prec.rstrip().endswith('(')))
        prime=[x for x in I if not x[2]]
        resto=t
        for z,_,par in I: resto=resto.replace(z,'\x01',1)
        resto=re.sub(r'\([^()]*\)',' ',resto); song=''
        if canz and len(prime)>1: song,prime=prime[0][0],prime[1:]
        if pers or not prime:
            per=pulisci(re.split(r'\x01',resto)[0] if prime else resto); per=re.sub(r'(?:\s*[,–—-]\s*|\s+)(per|for|pour|por|für|in|alla carriera|per il|per la)\s*$','',per).strip(' ,–—-:')
            per=re.split(r',? (?:per|for|pour|por) (?:il|la|le|i|gli|the|his|her|their|sa|son|su)\b| alla carriera| [–—-] ',per)[0]
            if pers and not per and prime: per=pulisci(resto.replace('\x01',' '))
            if per and (pers or not I): add(p,y,cat,per,'','',link(s),lang,m,'',True)
            continue
        au=re.sub(r'\x01',' ',resto); au=re.sub(r"\b(regia di|diretto da|directed by|réalisé par|de Regie|regie:?|prodotto da|produced by|musiche di)\b",' ',au,flags=re.I); au=re.sub(r'^[\s,:–—-]+|[\s,:–—-]+$','',re.sub(r'\s+',' ',au)); au=re.sub(r"^(di|by|de|d'|von|du|per|for|pour|da)\s+|\s+(per|for|pour|por|in|di|by|de|für|e|and)$",'',au,flags=re.I); au=re.sub(r'\s+[–—-]\s*$|^\s*[–—-]\s+','',au).strip(' ,:–—-')
        n='canzone «'+song+'»' if song else ''
        if len(prime)>1: n=(n+'; ' if n else '')+'anche per '+', '.join('«'+x[0]+'»' for x in prime[1:5])
        add(p,y,cat,prime[0][0],pulisci(au),'',link(prime[0][1]),lang,m,n)
def riga(p,lang,title,t,n0,extra=''):
    n=lib.R[n0:]; ys=Counter(r['y'] for r in n); cc=Counter((r['y'],r['c']) for r in n)
    LOG.append(f"{p:12s}|{title[:60]:60s}|n={len(n)} anni={len(ys)} {min(ys or [0])}-{max(ys or [0])} max={max(cc.values() or [0])} {t} {extra}"+(f" es: {n[-1]['y']} {n[-1]['c'][:20]}: {n[-1]['t'][:30]} / {n[-1]['au'][:30]}" if n else ''))
    return n
def M(p,lang,title,cols,dy=0,ultimo=False,sel=None,yf=None):
    """tabelle con una colonna per categoria. cols = [(regex dell'intestazione, categoria, 'f' film | 'p' persona | 'P' persona anche senza film, principale)]"""
    r=page(lang,title); n0=len(lib.R)
    for t in r.select('table.wikitable, table.sortable'):
        if sel and not re.search(sel,' > '.join(heads(t)),re.I): continue
        g=grid(t)
        if len(g)<2: continue
        k=next((i for i in range(min(3,len(g)-1)) if any(c and HANNO.match(c.t) for c in g[i])),None)
        if k is None: continue
        h=g[k]; iy=next(i for i,c in enumerate(h) if c and HANNO.match(c.t)); usate=set()
        # se c'è sia «edizione» sia «anno», vale l'anno
        for i,c in enumerate(h):
            if c and re.match(r'^(year|año|anno|année|date|fecha|jahr|data)',c.t,re.I): iy=i; break
        for x in g[k+1:]:
            if iy>=len(x) or x[iy] is None or not anni(x[iy].t): continue
            y=yf(x[iy].t) if yf else cerimonia(p,x[iy].t,ultimo,dy); fatte=set()
            for rx,cat,tipo,m in cols:
                for i,c in enumerate(h):
                    if i==iy or c is None or i>=len(x) or x[i] is None or id(x[i]) in fatte or not re.search(rx,c.t,re.I) or x[i] is x[iy]: continue
                    fatte.add(id(x[i])); cella(p,y,cat,x[i],lang,m,tipo)
                    break
    return riga(p,lang,title,'colonne',n0)
def cella(p,y,cat,c,lang,m,tipo):
    if VUOTO.match(pulisci(c.t)): return
    e=c.e
    if e.find('li'): pezzi=e.find_all('li')
    else: pezzi=[e]
    for z in pezzi:
        if tipo=='P': voce(p,y,cat,z,lang,m,True,False,False,False)
        elif z.find('i') : voce(p,y,cat,z,lang,m,False,False,False,False)
        elif tipo=='f':
            v=[pulisci(q) for q in txt(z).split('\n') if pulisci(q)]
            if not v: continue
            a=v[1] if len(v)>1 else ''; q=re.match(r'^(.*?)\s*\(([^()]*)\)$',v[0]); s=re.split(r'\s+(?:by|de|di|–)\s+(?=[A-Z])',v[0]) if lang=='en' and not a and not z.find('a') else [v[0]]
            add(p,y,cat,v[0],re.sub(r'^\(|\)$|^(by|directed by|dir\.?|de|di)\s+','',a,flags=re.I),'',link(z),lang,m)
        else:
            t=pulisci(one(z)); add(p,y,cat,t,'','',link(z),lang,m,'',True)
def E(p,lang,title,cat_=None,anno=None,dy=0,liv='h2|h3|h4',sez=None,salta=None,sep=r'\s*[:：]\s*|\s+[–—-]\s+',tab=False,solo=None,yf=None,prima=True,inv=False):
    """pagina con un titoletto per anno e, sotto, voci «categoria: vincitore» (o categoria con elenco annidato)"""
    r=page(lang,title); n0=len(lib.R); y=None; persi=Counter()
    for h in r.find_all(liv.split('|')+['li','dt','p','tr']):
        if h.name[0]=='h':
            t=txt(h); a=anni(t); 
            if salta and re.search(salta,t,re.I): y=None; continue
            y=(yf(t) if yf else cerimonia(p,t,False,dy)) if a and len(t)<70 else (None if h.name=='h2' else y); continue
        if not y or h.name in('dt','p','tr'): continue
        if h.find_parent('li') or h.find_parent('table'): continue
        own=bs4.BeautifulSoup(str(h),'lxml').find('li'); sub=[]
        for u in own.find_all(['ul','ol','dl']): sub+=[z for z in u.find_all(['li','dd']) if not z.find_parent(['li']) or z.find_parent('li') is own or True]; u.decompose()
        t=one(own)
        if inv: # «vincitore – categoria»
            q=re.split(r'\s+[–—-]\s+',t); c=cat_(q[-1]) if len(q)>1 else None
            if not c: persi[q[-1][:40]]+=1; continue
            c,m,tipo=c
            for x in list(own.descendants):
                if isinstance(x,bs4.NavigableString) and re.search(r'\s[–—-]\s',str(x)): x.replace_with(re.split(r'\s[–—-]\s',str(x))[0])
            voce(p,y,c,own,lang,m,'Migliore att' in c and not own.find('i'),False,False,False); continue
        q=re.split(sep,t,maxsplit=1)
        c=cat_(q[0]) if cat_ else None
        if not c:
            persi[q[0][:40]]+=1; continue
        c,m,tipo=c if isinstance(c,tuple) else (c,int(c=='Miglior film'),None)
        tipo=tipo or ('P' if re.search('carriera|onorari',c) else None)
        if len(q)>1 and q[1].strip():
            # toglie l'etichetta della categoria dall'HTML
            hh=own.decode_contents(); s2=None
            for x in list(own.descendants):
                if isinstance(x,bs4.NavigableString):
                    k=re.search(sep if x.strip()!=q[0].strip() else r'$^',str(x)) 
                    if k: x.replace_with(str(x)[k.end():]); break
                    x.replace_with('')
            voce(p,y,c,own,lang,m,tipo=='P',False,False,False)
        else:
            b=[z for z in sub if z.find(['b','strong'])] or (sub[:1] if prima else sub)
            for z in b: voce(p,y,c,z,lang,m,tipo=='P',False,False,False)
    return riga(p,lang,title,'per anno',n0,'IGNOTE '+str(persi.most_common(12)) if persi else '')
def K(p,lang,title,cat_,cc=r'categor|kategorie|award|récompense|prix|prize',cv=r'winner|preisträg|recipient|récompens|lauréat|gewinner|acteur|artiste',cf=r'film|title|titre',cd=r'réalisat|director|regie',dy=0,anno=None,sel=None,yf=None):
    """una tabella per anno, con la categoria in colonna"""
    r=page(lang,title); n0=len(lib.R); persi=Counter()
    for t in r.select('table.wikitable, table.sortable'):
        H=' > '.join(heads(t)); 
        if sel and not re.search(sel,H): continue
        y=anno or (yf(H) if yf else cerimonia(p,H,False,dy))
        if not y: continue
        g=grid(t); h=g[0]
        f=lambda rx,no=(): next((i for i,c in enumerate(h) if c and i not in no and re.search(rx,c.t,re.I)),None)
        ic=f(cc); iv=f(cv,(ic,)); jf=f(cf,(ic,iv)); jd=f(cd,(ic,iv,jf))
        if ic is None or iv is None and jf is None: continue
        for x in g[1:]:
            G=lambda i: x[i] if i is not None and i<len(x) else None
            if G(ic) is None: continue
            c=cat_(pulisci(G(ic).t))
            if not c: persi[G(ic).t[:40]]+=1; continue
            c,m,tipo=c if isinstance(c,tuple) else (c,int(c=='Miglior film'),None)
            w,fi,di=G(iv),G(jf),G(jd)
            if w is not None and w.e.find('li'): # vincitore in grassetto fra i candidati
                b=[z for z in w.e.find_all('li') if z.find(['b','strong'])]
                for z in b[:3]: voce(p,y,c,z,lang,m,tipo=='P',False,False,False)
                continue
            if fi is not None and pulisci(fi.t) and not VUOTO.match(pulisci(fi.t)): add(p,y,c,pulisci(fi.t),nomi(w) if w is not None and not VUOTO.match(pulisci(w.t)) else nomi(di),'',fi.l,lang,m)
            elif w is not None: cella(p,y,c,w,lang,m,tipo or 'p')
    return riga(p,lang,title,'tabella per anno',n0,'IGNOTE '+str(persi.most_common(12)) if persi else '')
def T(p,lang,title,cat,n=1,m=0,dy=0,liv='h3|h4|h2',yf=None,sel=None):
    """una classifica per anno (titoletto = anno): prende i primi n"""
    r=page(lang,title); n0=len(lib.R)
    for t in r.select('table'):
        H=heads(t)
        if not H or not anni(H[-1]) or sel and not re.search(sel,' > '.join(H)): continue
        y=yf(H[-1]) if yf else cerimonia(p,H[-1],False,dy); g=grid(t); h=g[0]
        jf=next((i for i,c in enumerate(h) if c and HFILM.search(c.t)),None); jd=next((i for i,c in enumerate(h) if c and re.search('director|regist|réalis',c.t,re.I)),None)
        if jf is None: continue
        righe=[x for x in g[1:] if jf<len(x) and x[jf] is not None]
        mar=[x for x in righe if x[jf].bg or x[jf].b]
        for x in (mar if 0<len(mar)<len(righe) and n==1 else righe)[:n]: add(p,y,cat,pulisci(x[jf].t.split('\n')[0]),nomi(x[jd]) if jd is not None and jd<len(x) else '','',x[jf].l,lang,m)
    return riga(p,lang,title,'classifica',n0)
def C(p,lang,title,cat,n=1,m=0,dy=0):
    """classifiche annuali in tabelle uniche: una riga con l'anno, poi le posizioni"""
    r=page(lang,title); n0=len(lib.R)
    for t in r.select('table.wikitable'):
        y=None; h=heads(t); k=0
        g=grid(t); jf=jd=None
        for x in g:
            c=[z for z in x if z is not None]
            if not c: continue
            if jf is None and any(HFILM.search(z.t) for z in c):
                jf=next(i for i,z in enumerate(x) if z and HFILM.search(z.t)); jd=next((i for i,z in enumerate(x) if z and re.search('director|regist|réalis',z.t,re.I)),None)
            if len({id(z) for z in c})==1:
                y=cerimonia(p,c[0].t,False,dy); k=0
                continue
            if not y or jf is None or HFILM.search(x[jf].t if x[jf] else ''): continue
            z=re.match(r'\s*(\d+)',c[0].t); k=int(z.group(1)) if z else k+1
            if k<=n and jf<len(x) and x[jf]: add(p,y,cat,pulisci(x[jf].t.split('\n')[0]),nomi(x[jd]) if jd is not None and jd<len(x) and x[jd] else '','',x[jf].l,lang,m)
    return riga(p,lang,title,'classifica',n0)
def X(p,lang,title,anno,cat_,sez=None):
    """pagina di una sola edizione: riquadri «categoria sopra, candidati sotto col vincitore in grassetto», oppure paragrafi «categoria: vincitore»"""
    r=page(lang,title); n0=len(lib.R); fatte=set(); persi=Counter()
    def voci(e,c,m,tipo):
        lista=[z for z in e.find_all('li')]
        b=[z for z in lista if z.find(['b','strong'])] or ([z for z in lista if '‡' in z.get_text()]) or lista[:1]
        if not lista:
            h=e.decode_contents(); b=[bs4.BeautifulSoup('<li>'+z+'</li>','lxml').li for z in re.split(r'\n',h) if z.strip()]
            gr=[z for z in b if z and z.find(['b','strong'])]; b=gr or b
        for z in b[:4]:
            z=bs4.BeautifulSoup(str(z),'lxml').find('li')
            for u in z.find_all(['ul','ol','dl']): u.decompose()
            n=len(lib.R); voce(p,anno,c,z,lang,m,tipo=='P',False,False,False)
            if len(lib.R)==n and pulisci(one(z)) and not VUOTO.match(pulisci(one(z))): add(p,anno,c,pulisci(re.split(r'\s+[–—-]\s+|, ',one(z))[0]),'','',link(z),lang,m,'',tipo!='f')
    for t in r.select('table'):
        g=grid(t); fatte=set()
        if g and any(c and re.match(r'(presenter|performer|name\(s\)|artist\(s\))',c.t,re.I) for c in g[0]): continue # chi presenta la serata, non chi vince
        for i,x in enumerate(g):
            for j,c in enumerate(x):
                if c is None or id(c) in fatte: continue
                q=cat_(pulisci(c.t.split(', ')[0])) if len(c.t)<75 or c.e.find(['ul','li']) else None
                if not q: continue
                fatte.add(id(c))
                # categoria e candidati nella stessa cella, oppure nella cella sotto
                if c.e.find('li') and not c.h: voci(c.e,*q); continue
                d=next((g[k][j] for k in range(i+1,min(i+2,len(g))) if j<len(g[k]) and g[k][j] is not None and g[k][j] is not c),None)
                if d is not None and not (cat_(pulisci(d.t)) and d.h): voci(d.e,*q)
                elif j+1<len(x) and x[j+1] is not None and x[j+1] is not c: voci(x[j+1].e,*q)
    if len(lib.R)==n0:
        for e in r.find_all(['p','li','dt']):
            if e.find_parent('table') or e.find_parent('li'): continue
            e=bs4.BeautifulSoup(str(e),'lxml').find(e.name); sub=e.find_all('li')
            t=txt(e).split('\n')[0]; k=re.split(r'\s*:\s*|\s+[–—-]\s+',t,maxsplit=1); q=cat_(pulisci(k[0]))
            if not q: continue
            if sub: voci(e.find(['ul','ol','dl']),*q); continue
            nx=None
            for x in list(e.descendants): # toglie l'etichetta
                if isinstance(x,bs4.NavigableString):
                    z=re.search(r':|\s[–—-]\s',str(x))
                    if z: x.replace_with(str(x)[z.end():]); break
                    x.replace_with('')
            v=[z.strip(' ,') for z in e.decode_contents().split('\n') if z.strip(' ,')]
            for z in v[:4]:
                z=bs4.BeautifulSoup('<li>'+z+'</li>','lxml').li
                if z and pulisci(one(z)): voci(bs4.BeautifulSoup('<ul>'+str(z)+'</ul>','lxml').ul,*q)
    return riga(p,lang,title,'edizione',n0)
def preferiti(t):
    """categorie di People's Choice e Kids' Choice che riguardano il cinema"""
    s=re.sub(r"^(the )?(favou?rite|best|most) (all-around )?",'',t,flags=re.I).strip(' :'); l=s.lower()
    if re.search(r'\btv\b|televis|music(?!al)|album|series|band|video game|website|web |book|sport|athlete|singer|social|podcast|show\b|country|reality|influenc|villain (on|in) tv|streaming|cable|late night|daytime|sitcom|network',l) : 
        if not re.search('motion picture|movie|film',l) or re.search(r'tv|televis|show',l): return None
    if l in('film','films','movie','movies','motion picture','motion pictures') and not re.match('fav|best|most',t,re.I): return None
    if not re.search(r'motion picture|movie|film|action star|comedic star|dramatic star|on-screen team|animated voice|voice from an',l): return None
    if re.search('song|theme',l): return ("Canzone da film preferita",0,'p')
    v=[(r'voice',"Voce d'animazione preferita",0,'P'),(r'(supporting).*(actress|female)','Attrice non protagonista preferita',0,'P'),(r'(supporting).*(actor|male)','Attore non protagonista preferito',0,'P'),
       (r'(breakout|new|young|under 25).*(actress|star|actor|performer)','Rivelazione preferita',0,'P'),(r'(action|thriller).*(actress)|(actress|female).*action|action.*female',"Attrice d'azione preferita",0,'P'),(r'(action|thriller).*(actor|star)|actor.*action|action star',"Attore d'azione preferito",0,'P'),
       (r'(comed\w*).*(actress)',"Attrice comica preferita",0,'P'),(r'(comed\w*).*(actor|star)|comedic star',"Attore comico preferito",0,'P'),(r'(dram\w*).*(actress)',"Attrice drammatica preferita",0,'P'),(r'(dram\w*).*(actor|star)',"Attore drammatico preferito",0,'P'),
       (r'actress|female','Attrice preferita',0,'P'),(r'\bactor\b|\bmale\b','Attore preferito',0,'P'),(r'duo|team|couple|chemistry|ensemble|cast\b','Coppia o cast preferito',0,'f'),(r'superhero|villain|butt|star|performer|icon|hero','Personaggio o divo preferito',0,'P'),
       (r'animated|cartoon',"Film d'animazione preferito",0,'f'),(r'comed','Commedia preferita',0,'f'),(r'dram','Film drammatico preferito',0,'f'),(r'horror|thriller','Thriller o horror preferito',0,'f'),(r'action','Film d\'azione preferito',0,'f'),(r'family','Film per famiglie preferito',0,'f'),(r'independent|indie','Film indipendente preferito',0,'f'),(r'franchise|sequel','Saga preferita',0,'f'),(r'sci','Film di fantascienza preferito',0,'f')]
    for a,c,m,tp in v:
        if re.search(a,l): return (c,m,tp)
    if re.fullmatch(r'(overall )?(new )?(motion picture|movie|film)( of the year| of \d{4})?',l): return ('Film preferito',1,'f')
    return None
def A(p,lang,title,cat):
    """elenco «anno persona - film» o «anno - attore as personaggio - film» (o «in film»); con più premiati, ognuno ha la sua riga"""
    r=page(lang,title); n0=len(lib.R)
    for e in r.find_all('li'):
        m=re.match(r'^((?:19|20)\d\d)\s*[–—-]\s*(.+?)\s+as\s+(.+?)\s+(?:[–—-]|in(?= [A-Z]))\s*(.+)$',one(e)) or re.match(r'^((?:19|20)\d\d)\s*[–—-]?\s*([^\d\s–—-].*?)()\s+[–—-]\s+(.+)$',one(e))
        if m: add(p,int(m[1]),cat,pulisci(m[4]),pulisci(m[2]),'',next((link(x) for x in reversed(e.find_all('i')) if link(x)),None),lang,0,'',0)
        else:
            m=re.match(r'^((?:19|20)\d\d)\s*[–—-]\s*([^–—]+)$',one(e))
            if m: add(p,int(m[1]),cat,pulisci(m[2]),'','',link(e),lang,0,'',1)
    riga(p,lang,title,'elenco',n0)

PASC=[(re.compile(r'miglior[ie]?\s+(?:interpretazione\s+)?attore|migliore interpretazione maschile',re.I),'Migliore attore',1),(re.compile(r'miglior[ie]?\s+attrice',re.I),'Migliore attrice',1),(re.compile(r'migliore interpretazione',re.I),'Migliore interpretazione',1),(re.compile(r'miglior[ie]?\s+film(?: straniero)?',re.I),'Premio Pasinetti (miglior film)',0),(re.compile(r'(?:premio per il film più innovativo|premio speciale|pasinetti speciale|menzion[ei] special[ei])(?: al regista)?',re.I),'Premio speciale',0)]
def P(p,lang,title):
    """Premio Pasinetti: «anno - film, miglior attore, persona», «anno - Miglior film: film, regia di…», «Miglior attore: persona per film», con le altre categorie dell'anno sotto"""
    r=page(lang,title); n0=len(lib.R); y=None; dopo=None
    def esamina(t,e):
        nonlocal y,dopo
        z=re.match(r'^((?:19|20)\d\d)\s*[–—-]?\s*',t)
        if z and e.name=='li': y=int(z[1]); t=t[z.end():]; dopo=None
        t=re.sub(r"\s*\((?:regia di|del regista)[^()]*\)|\s*\(ex aequo\)",'',t).strip(' ,')
        if not y or not t: return
        def film(s): # titolo e, fra parentesi, l'originale
            s=re.sub(r'\s*,?\s*\([^()]*\)\s*$','',s.strip(' ,.–-')).strip(' ,')
            a=next((x for x in e.select('a[href]') if one(x) and (one(x)==s or s.startswith(one(x)) and len(one(x))>.6*len(s))),None)
            return s,link(bs4.BeautifulSoup(str(a),'lxml')) if a else None
        c=next(((m,cat,pers) for rx,cat,pers in PASC for m in [rx.search(t)] if m),None)
        if c is None:
            v=t.split(', ')
            if len(v)>1: f,l=film(', '.join(v[:-1])); add(p,y,'Premio Pasinetti (miglior film)',f,v[-1],'',l,lang,1)
            return
        # la prima categoria nominata nella riga
        c=min(((m,cat,pers) for rx,cat,pers in PASC for m in [rx.search(t)] if m),key=lambda x:x[0].start())
        m,cat,pers=c; prima,resto=t[:m.start()].strip(' ,:'),t[m.end():].strip(' ,:')
        if not prima and not resto: dopo=cat; return
        if prima and pers and re.match('per ',resto): # «persona, miglior attrice per film di…»
            f,l=film(re.split(r'\s+di\s+(?=[A-Z][a-z]+ [A-Z])',resto[4:])[0]); add(p,y,cat,f,prima,'',l,lang); return
        if prima and not resto and ', ' in prima: prima,resto=prima.rsplit(', ',1) # «Wanda, Barbara Loden miglior film straniero»
        if prima: # «film, categoria, persona», a volte seguita da una seconda categoria per lo stesso film
            f,l=film(prima); altra=next((x for x in re.finditer(r',?\s+(?:e )?(?:menzione speciale come )?(miglior[ei]? (?:attore|attrice)),?\s*',resto)),None)
            a=resto[:altra.start()] if altra else resto
            add(p,y,cat,f,re.sub('^ex aequo ','',a).strip(' ,'),'',l,lang,int(cat.startswith('Premio Pas')))
            if altra: add(p,y,'Migliore attore' if altra[1].endswith('attore') else 'Migliore attrice',f,resto[altra.end():].strip(' ,'),'',l,lang)
            return
        if pers:
            v=re.split(r'\s+per\s+',resto,maxsplit=1)
            if len(v)==2: f,l=film(re.split(r'\s+e Alba Rohrwacher per ',v[1])[0]); add(p,y,cat,f,v[0],'',l,lang)
        elif cat.startswith('Premio Pas'):
            v=re.split(r',?\s+(?:regia (?:di |dei )|di (?=[A-Z][a-z]+ [A-Z]))',resto,maxsplit=1); f,l=film(v[0]); add(p,y,cat,f,v[1] if len(v)>1 else '','',l,lang,1)
    inizio=next(h for h in r.find_all('h2') if 'Vincitori' in h.get_text())
    for e in inizio.find_all_next(['li','dd','h2']):
        if e.name=='h2': break
        if e.find_parent(['li','dd']): continue
        for riga_ in [x for x in re.split(r'\s*\n\s*',txt(e)) if x.strip()]: esamina(re.sub(r'\s+([,:;)])',r'\1',riga_.strip()),e)
    # i premi speciali scritti come frase restano fuori
    return riga(p,lang,title,'elenco Pasinetti',n0)
