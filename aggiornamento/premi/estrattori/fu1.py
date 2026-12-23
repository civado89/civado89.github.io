# fumetti: fonti ufficiali e tabelle
from lib import *
import lib, html as H2, re
def T(f):
    s=open(sito(f),encoding='utf-8',errors='replace').read()
    s=re.sub(r'(?s)<(script|style|svg|head|nav|header|footer)\b.*?</\1>','',s); s=re.sub(r'\s+',' ',s)
    t=re.sub(r'<(br|/p|/li|/h\d|/tr|/div|/td|/th|li|p|h\d|div|/ul|ul)\b[^>]*>','\n',t if False else s); t=H2.unescape(re.sub(r'<[^>]+>','',t)); t=re.sub(r'[ \t\xa0\u200b]+',' ',t); return re.sub(r'\s*\n\s*','\n',t)
PEN=re.compile(r'\b(Writer(?!/Artist:? ?(Drama|Humor))|Artist|Cartoonist|Penciller|Penciler|Inker|Letterer|Lettering|Colou?r|Cover|Talent|Hall of Fame|Painter|Editor|Achievement|Spirit|Newcomer|Designer|Journalis|Creator|Publisher|Pioneer|Person|Retailer|Coloring|Multimedia|Recognition|Lifetime|Humanitarian|Bob Clampett|Educator)',re.I)
WORK=re.compile(r'(Journalis(m|tic) Presentation|Publication|Periodical|Series|Album|Story|Issue|Book|Presentation|Project|Strip|Anthology|Comic\b|Comics\b(?!.*Journalist$)|Edition|Work\b)',re.I)
def isp(c): 
    if re.search(r'Writer/Artist|Hall of Fame|Best (Writer|Artist|Penciller|Inker|Letter|Color|Cover|Paint|Editor|New Talent)|Coloring|Lettering|Cover Artist|Cartoonist',c,re.I): return True
    return bool(PEN.search(c)) and not WORK.search(c)
def en(p,y,c,s,main=False,persona=None,lang='en'):
    s=re.sub(r'\s*\((tie|ex aequo)\)\s*$|^\(?tie\)?:?,?\s*','',s.strip(),flags=re.I).strip(' ,;*')
    if not s or re.match(r'(no (award|winner)|not awarded|\[|none)',s,re.I): return
    pe=isp(c) if persona is None else persona
    ed='';m=re.match(r'^(.*?),?\s*\(([^()]*(?:\([^()]*\)[^()]*)?)\)\.?$',s)
    if m and m[1]: s,ed=m[1].strip(' ,'),m[2]
    if pe:
        m=re.match(r'^(.+?)(?:,? for |, | \()(.+?)\)?$',s)
        nm,w=(m[1],m[2]) if m and not re.match(r'(Jr|Sr|II)\b',m[2]) else (s,'')
        q=re.match(r'^(.+?),? (?:&|and) ([^,&]+), (.+)$',s)
        add(p,y,c,nm,'',ed,None,lang,main,('per '+w) if w and len(w)<160 else '',True); return
    m=re.match(r'^(.+?),? (?:edited |created |written |adapted |translated |designed |story |directed |produced )?by (.+)$',s)
    b=re.match(r'^(.+?), by (.+)$',s) or re.match(r'^(.+?), (?:edited|adapted|created|written) by (.+)$',s) or m
    t,a=(b[1],b[2]) if b else (s,'')
    a=re.sub(r'[,;]? (translated|translation|adapted) by .*','',a); t=t.strip(' ,“”"')
    add(p,y,c,t,a,ed,None,lang,main)
if __name__=='__main__':
    # EISNER
    MAIN_E={'Best Graphic Album–New','Best Graphic Album-New','Best Continuing Series','Best Graphic Album: New','Best Graphic Album','Best Graphic Album (New)'}
    for f in ('1980s','1990s','2000s','2010s','2020s'):
        y=None
        for l in T(f'eis_{f}.html').split('\n'):
            m=re.match(r'^((?:19|20)\d\d) (?:Will )?(Eisner|Kirby) Award(?!.*Call)',l)
            if m: y=int(m[1]); PR='eisner' if m[2]=='Eisner' else 'kirby'; continue
            if re.match(r'(19|20)\d\d$',l): continue
            if not y: continue
            m=re.match(r'^((?:Best|Hall of Fame|Voter|Judges|The Comics|Bob|Bill|Russ|Talent|Special|Outstanding)[^:]{0,90}?(?::? (?:New|Reprint|Drama|Humor|Black & White|Color))?): ?(.+)$',l)
            if not m: continue
            c,w=m[1].strip(),m[2]
            if re.search('Retailer|Manning|Clampett|Finger',c): continue
            for k in (re.split(r'(?<=\)); (?:and )?|(?<=\)) and (?=[A-Z“])|\(tie\)[;,]? ',re.sub(r'^\(?tie\)?:? ?','',w)) if ('tie' in w.lower() or ');' in w) else [w]):
                if 'Hall of Fame' in c or 'Judges' in c or 'Voter' in c:
                    for q in re.split(r', (?!Jr)|; | and ',k): en(PR,y,'Hall of Fame',re.sub(r'^and ','',q),persona=True)
                else: en(PR,y,c,k)
    y=ANNO; on=False
    for l in T('eisner.html').split('\n'):
        if m:=re.search(r'Eisner Award Winners (20\d\d)',l): y=int(m[1]); on=y>=2026; continue
        m=re.match(r'^(Best[^:]{3,80}): (.+)$',l) if on else None
        if m: en('eisner',y,m[1],m[2])
    # HARVEY
    cat=None
    L=T('harvey_prev.html').split('\n'); i=[k for k,l in enumerate(L) if 'Previous Categories' in l][0]
    for l in L[i:]:
        m=re.match(r'^((?:19|20)\d\d):? (.+)$',l)
        if m and cat:
            if 'October' in m[2]: break
            en('harvey',int(m[1]),cat,m[2],persona=True if re.search('HALL|HERO|HUMOR',cat,re.I) else None)
        elif re.match(r'(BEST|MOST|SPECIAL|THE )',l) : cat=re.sub(r'\b(Or|Of|In|From)\b',lambda k:k[0].lower(),l.title().replace("'S","'s"))
        elif l.startswith('Best European') and '|' not in l: cat='Best European Book'
    y=None
    for l in T('harvey_win.html').split('\n'):
        m=re.match(r'^(20\d\d) Winners',l)
        if m: y=int(m[1]); continue
        m=re.match(r'^((?:Book of|Digital|Best|Harvey Awards Hall|International Spot|Comics Industry)[^:]+?)(?:: ?| [–-] )(.+)$',l)
        if m and y==2018 and 'European' in m[1]: continue
        if y and m: en('harvey',y,re.sub(r'\s*Award$','',m[1]),m[2],main=m[1].startswith('Book of the Year'),persona=bool(re.search('Hall|Spotlight|Pioneer',m[1])))
    # LUCCA
    y=None
    for l in open(sito('lca_albo-doro-2.txt')).read().split('\n')+[]:
        l=l.strip(); m=re.match(r'^(19|20)\d\d$',l)
        if m: y=int(l); continue
        if not y: continue
        m=re.match(r'^([^:]{4,140}): ?(.+)$',l)
        if not m: continue
        c,w=m[1].strip(),m[2].strip()
        c=re.sub(r'\s*\(ex aequo\)','',c)
        if re.search(r'concorso|Packaging|Segnalazion|Generazioni|Self Area|Project|Realtà|Gran Guinigi Pro',c,re.I) and not c.startswith('Yellow'): continue
        pe=bool(re.search(r'Maestr|autore|disegnatore|sceneggiatore|editore|carriera|una vita|maestro|soggettista|Autrice|traduzione|esordiente|autor\b|Premi del Salone|Giuria|iniziativa|Lettering|Colore|Coordinatore|animatore|critico|saggista|Targa|merito|Menzione',c,re.I)) and not re.search("Fumetto dell|graphic novel|Miglior fumetto|serie",c)
        if pe and not re.search(r'esordiente|iniziativa',c) or (pe and y<2005):
            for k in (re.split(r', (?=[A-ZÉ])',w) if c.startswith('Premi del Salone') else re.split(r' [–-] (?=[A-Z])',w) if len(w)<120 else [w]):
                q=re.match(r'^(.+?)(?: (?:per|con) (.+?))?(?: \(([^()]*)\))?\.?$',k); add('lucca',y,c,q[1],'','',None,'it',False,('per '+q[2]) if q[2] else (q[3] or ''),True)
            continue
        for k in re.split(r' – (?=[A-Z0-9])',w) if 'ex aequo' in m[1] else [w]:
            k=re.sub(r',? con (la )?traduzione.*','',k)
            ed='';q=re.match(r'^(.+?) \(([^()]+)\)\.?$',k)
            if q: k,ed=q[1],q[2]
            q=re.match(r'^(.+?),? di (.+?)(?:, ([^,]+))?$',k)
            t,a,e2=(q[1],q[2],q[3] or '') if q else (k,'','')
            # titolo con " di " interno: prova l'ultimo ", di "
            q2=re.match(r'^(.+), di ([^,]+(?:,[^,]+)*?)(?:, ([^,]+))?$',k)
            if q2: t,a,e2=q2[1],q2[2],q2[3] or ''
            elif q and re.match(r'^[a-z]',a): 
                q3=re.match(r'^(.+) di ([A-ZÉ].+?)(?:, ([^,]+))?$',k)
                if q3: t,a,e2=q3[1],q3[2],q3[3] or ''
            add('lucca',y,c,t,a,ed or e2,None,'it',bool(re.search(r"Fumetto dell.anno|Miglior graphic novel",c)))
    # hahn: categorie/vincitori con *
    CAT=re.compile(r'^(Best|Favou?rite|Outstanding|Most|Hall|Women|Volunteer|Promising|Special|Lulu|Kimberly|Breakout|Greatest|Character|Hero|Villain|Moment|Lifetime|Talent)\b',re.I)
    def hh(p,f,y):
        s=open(sito(f'hh_{f}.php'),encoding='utf-8',errors='replace').read()
        s=re.sub(r'(?s)<(script|style|head).*?</\1>','',s); s=re.sub(r'\s+',' ',s); t=re.sub(r'<(br|/?p|/?li|/?h\d|/?div|/?td|/?tr|/?dt|/?dd|/?ul)\b[^>]*>','\n',s); t=H2.unescape(re.sub(r'<[^>]+>','',t)); L=[q.strip() for q in t.split('\n') if q.strip()]
        k=[i for i,q in enumerate(L) if re.search('Main page',q,re.I)]; L=L[(k[-1]+1) if k else 0:]; cat=None;n=0
        for q in L:
            q=re.sub(r'^font color[^>]*>','',q)
            if q.endswith('*'):
                if cat: en(p,y,cat,q.strip(' *')); n+=1
            elif CAT.match(q) and '(' not in q[:60] and len(q)<90: cat=q
        return n
    print('eis88',hh('eisner','eisner88',1988) if not any(r['p']=='eisner' and r['y']==1988 for r in lib.R) else 'gia')
    print('wizard',[(y,hh('wizard',f'wizard{y%100:02d}',y)) for y in range(1993,2007)])
    print('lulu',[(y,hh('lulu',f'lulu{y%100:02d}',y)) for y in range(1997,2008)])
    from collections import Counter
    json.dump(lib.R,open(CART+'r_fu1.json','w'),ensure_ascii=False)
    for p in ('kirby','eisner','harvey','lucca','wizard','lulu'):
        X=[r for r in lib.R if r['p']==p]; c=Counter(r['y'] for r in X); print(p,len(X),sorted(c.items()))
