# fumetti: Wikipedia (tabelle ed elenchi)
from lib import *
import lib
from fu1 import en,isp
def G(l,t,i=0):
    X=grid(tabs(page(l,t))[i]); n=len(X[0])
    return [r if len(r)>=n else r+[r[-1]]*(n-len(r)) for r in X]
def lis(l,t):
    r=page(l,t)
    for li in r.find_all('li'):
        if li.find_parent(['table','li']): continue
        h=heads(li)
        if h: yield h,li
def own(li):
    import copy
    x=copy.copy(li)
    for u in x.find_all(['ul','ol']): u.decompose()
    return one(x)
def winners(li):
    """testo del li, o dei figli se ex aequo"""
    s=own(li); ch=[own(c) for c in li.find_all('li')]
    return s,ch
PAR=re.compile(r'^(.+?)\s*\(([^()]+(?:\([^()]*\)[^()]*)?)\)\.?$')
def fr(p,y,c,s,main=False,persona=None,lang='fr',l=None,W=r',? pour (?:son album |l.album )?'):
    """Auteur pour Titre, Éditeur | Titre, de Auteur, Éditeur"""
    s=re.sub(r'\s*\((?:ISBN|à titre posthume|ex ?.?quo)[^)]*\)','',s).strip(' .;,')
    s=re.sub(r'\s+dans .{3,60}$','',s) if False else s
    ed='';m=PAR.match(s)
    if m and not re.search(r'\bt\. ?\d|tome|\bn°',m[2]): s,ed=m[1],m[2]
    m=re.match(r'^(.+?)'+W+r'(.+)$',s)
    if m:
        w=m[2]
        if re.search(r"^l'ensemble|^son œuvre|^le lancement|^toute",w): add(p,y,c,m[1],'','',None,lang,main,'per '+w,True); return
        k=re.match(r'^(.+), ([^,()]+)$',w)
        if k and not ed: w,ed=k[1],k[2]
        add(p,y,c,w,m[1],ed,l,lang,main); return
    m=re.match(r"^(.+?),? (?:de|d'|par|del|di|von|by|av|van|por) ?(?=[A-ZÉÀÖÅØ])(.+)$",s)
    if m and persona is not True:
        k=re.match(r'^(.+), ([^,()]+)$',m[2])
        a=m[2]
        if k and not ed and lang=='fr': a,ed=k[1],k[2]
        add(p,y,c,m[1],a,ed,l,lang,main); return
    if persona is None: persona=True
    add(p,y,c,s,'',ed,l,lang,main,'',persona)
if __name__=='__main__':
    # ---------- Angoulême
    D={}
    for g in G('fr',"Fauve d'or : prix du meilleur album")[1:]:
        k=(g[0].t,g[1].t,g[5].t); D.setdefault(k,[g[1].l,[],g[4].t])[1].append(re.sub(r'\s*\([sdc,\s]+\)$','',g[2].t)) 
    for (y,t,c),(l,a,e) in D.items(): add('angouleme',yr(y),c.replace(': prix du meilleur album',''),t,', '.join(dict.fromkeys(a)),e,l,'fr',bool(re.search(r"Fauve d.or|(Alfred|Alph-Art) du meilleur album( français)?$|Meilleure œuvre réaliste française|Alph-Art du meilleur album",c)) and 'étranger' not in c)
    for g in G('fr',"Grand prix de la ville d'Angoulême")[1:]:
        if yr(g[0].t): add('angouleme',yr(g[0].t),"Grand prix de la ville d'Angoulême",g[1].t,'','',g[1].l,'fr',True,g[2].t,True)
    for g in G('fr','Prix du patrimoine')[1:]: add('angouleme',yr(g[0].t),'Prix du patrimoine',g[1].t,g[2].t,g[3].t,g[1].l,'fr')
    for g in G('fr',"Prix du public du festival d'Angoulême")[1:]: add('angouleme',yr(g[0].t),'Prix du public',g[1].t,', '.join(dict.fromkeys([g[3].t,g[2].t])),g[4].t,g[1].l,'fr')
    for g in G('fr',"Prix spécial du jury du festival d'Angoulême")[1:]: add('angouleme',yr(g[0].t),'Prix spécial du jury',g[1].t,g[2].t,g[4].t,g[1].l,'fr')
    for g in G('fr',"Prix de la bande dessinée alternative")[1:]: add('angouleme',yr(g[0].t),'Prix de la bande dessinée alternative',g[1].t,'',g[2].t+(', '+g[3].t if g[3] and g[3].t else ''),None,'fr')
    for T_,cc in (('Prix René-Goscinny','Prix René-Goscinny'),('Prix jeune talent',None),('Fauve Polar SNCF',None),("Prix anciennement remis au festival d'Angoulême",None)):
        for h,li in lis('fr',T_):
            s=own(li); m=re.match(r'^((?:19|20)\d\d)\s*:\s*(.*)$',s)
            if not m: continue
            c=cc or re.sub(r'\s*\((?:19|20)\d\d.*$','',h[-1]); ch=[own(x) for x in li.find_all('li')]
            for w in (re.split(r' ; ',m[2]) if not ch else ch):
                w=re.sub(r'^éditions ','',re.sub(r', éditions ',', ',w)); pe=None
                k=re.match(r"^([^,]+(?: et [^,]+)?), ([^,]+(?:,[^,]+)?)(?:, ([^,]+))?(?:, (\d{4}))?\.?$",w)
                if re.search(r'pour ',w) or not k or re.search(r"diteur",c): fr('angouleme',m[1],c,w)
                else: add('angouleme',m[1],c,k[2],k[1],k[3] or '',None,'fr')
    # ---------- Francia/Belgio/Svizzera
    for g in G('fr','Grand prix de la critique')[1:]: add('acbd',yr(g[0].t),'Grand prix de la critique',g[1].t,', '.join(dict.fromkeys([g[3].t,g[2].t])),g[4].t,g[1].l,'fr',True)
    for g in G('fr','Prix Artémisia')[1:]: add('artemisia',yr(g[0].t),g[1].t,g[2].t,g[3].t,g[4].t,g[2].l,'fr',g[1].t=='Prix Artémisia')
    for g in G('fr','Grand prix RTL de la bande dessinée')[1:]: add('rtl',yr(g[0].t),'Grand prix RTL',g[3].t,', '.join(dict.fromkeys([g[2].t,g[1].t])),g[4].t,g[3].l,'fr',True)
    for g in G('fr','Prix de la BD du Point')[1:]: add('point',yr(g[0].t),'Prix de la BD du Point',g[2].t,g[1].t,g[3].t,g[2].l,'fr',True)
    for g in G('fr','Prix Jacques-Lob')[1:]: add('lob',yr(g[0].t),'Prix Jacques-Lob',g[1].t,'','',g[1].l,'fr',True,'',True)
    for g in G('fr','Prix Tournesol')[1:]:
        while len(g)<4: g.append(g[-1])
        add('tournesol',yr(g[0].t),'Prix Tournesol',re.sub(r"^Prix Super-Tournesol à l'occasion.*?: ?",'Super-Tournesol: ',g[1].t),re.sub(r' \((dessin|scénario|texte|couleur)[^)]*\)','',g[2].t) if g[2] is not g[1] else '',g[3].t if g[3] is not g[1] else '',g[1].l,'fr',True)
    for g in G('fr','Prix Château de Cheverny de la bande dessinée historique',1)[1:]: add('cheverny',yr(g[0].t),'Prix Château de Cheverny',g[3].t,', '.join(dict.fromkeys([g[2].t,g[1].t])),g[4].t,g[3].l,'fr',True)
    for g in G('fr',"Grand prix de l'Imaginaire de la meilleure bande dessinée")[1:]:
        if g[1].bg and g[1].b: add('imaginaire',yr(g[0].t),'Meilleure bande dessinée / manga',g[2].t,g[1].t,g[3].t,g[2].l,'fr',True)
    for g in G('fr','Prix Rodolphe-Töpffer')[1:]: add('topffer',yr(g[0].t),'Prix Töpffer Genève',g[1].t,re.sub(r' \(\d\)','',g[2].t),g[3].t,g[1].l,'fr',True)
    for i in (0,1):
        X=G('fr','Quai des Bulles',i)
        for g in X[1:]:
            for j in range(1,len(g)):
                if g[j] and g[j].t: fr('quaidesbulles',yr(g[0].t),re.sub(r"\s*\(.*",'',X[0][j].t),g[j].t,l=None)
    for h,li in lis('fr','Prix Rodolphe-Töpffer'):
        m=re.match(r'^(20\d\d|19\d\d)\s*: (.+)$',own(li))
        if m and 'Lauréat' not in h[-1] and re.search('Prix|prix',h[-1]):
            k=re.match(r'^(.+?), (.+?)\.?$',m[2]); add('topffer',m[1],h[-1].replace('Palmarès du ','').capitalize(),k[2] if k else m[2],k[1] if k else '','',None,'fr',False,persona=not k)
    for h,li in lis('fr','Prix Konishi'):
        m=re.match(r'^(20\d\d)\s*: (.+?) pour (?:sa|leur) traduction (?:du manga |de )?(.+?) (?:de|d\')\s*(.+?)\.?$',own(li))
        if m: add('konishi',m[1],'Prix Konishi (traduzione manga)',m[3],m[4],'',None,'fr',True,'traduzione: '+m[2])
    for h,li in lis('fr','Prix Landerneau'):
        m=re.match(r'^(20\d\d)\s*: (.+)$',own(li))
        if m and 'BD' in h[-1]: 
            k=re.match(r"^(.+?),? pour (.+?)\.?,? (?:chez |aux |, )?(?:Éditions )?(?:chez )?([A-ZÉ][^,]+?)?\.?$",m[2]); fr('landerneau',m[1],'Prix Landerneau BD',re.sub(r' (chez|aux éditions) ',', ',m[2]),True)
    for h,li in lis('fr','Prix des libraires de bande dessinée'):
        m=re.match(r'^((?:19|20)\d\d)\s*: (.+)$',own(li))
        if m and 'Lauréats' in h[-1]:
            s=re.sub(r'\s*\(ISBN[^)]*\)','',m[2]); k=re.match(r'^((?:.+?\([^)]*(?:scénario|dessin|couleur|texte)[^)]*\)(?:,| et|;)? ?)+)(.+?)(?:, ([^,]+))?(?:, (\d{4}))?\.?$',s)
            if k: add('libraires',m[1],'Prix des libraires' if 'Mention' not in h[-1] else 'Mention spéciale pass Culture',re.sub(r', (Marcinelle|Bruxelles|Paris)$','',k[2]),re.sub(r' ?\([^)]*\)','',k[1]).strip(' ,'),k[3] or '',None,'fr','Mention' not in h[-1])
            else: print('LIB?',s[:100])
    for h,li in lis('fr','Prix de la BD Fnac'):
        m=re.match(r'^Lauréat[e]? (20\d\d)\s*: (.+)$',own(li))
        if m: fr('fnac',m[1],h[-1],re.sub(r'\(traduction[^)]*\)|, adaptation.*','',m[2]),'Belgique' not in h[-1],W=r'@@')
    for h,li in lis('fr','Prix Albert-Uderzo'):
        s,ch=winners(li); y=yr(h[-1])
        m=re.match(r'^(20\d\d)\s*: (.+)$',s)
        if h[0]!='Liste des lauréats': continue
        if m and m[2]: fr('uderzo',m[1],'Prix Albert-Uderzo',m[2],True)
        else:
            m=re.match(r'^([^:]+): (.+)$',s)
            if m and y: 
                for w in m[2].split(' ex aequo avec '): fr('uderzo',y,m[1],w,'album' in m[1])
    for h,li in lis('fr','Prix Atomium'):
        m=re.match(r'^([^:]+)\s*: (.+)$',own(li)); y=yr(' '.join(h))
        if m and y and len(m[1])<90: fr('atomium',y,re.sub(r'\s*\(.*','',m[1]),m[2],False,W='@@')
    for h,li in lis('fr','Prix Saint-Michel'):
        if 'Lauréats' not in h[0]: continue
        s,ch=winners(li); y=yr(h[-1])
        if y: 
            m=re.match(r'^([^:]+?)\s*(?:\(ex.?.?quo\))?\s*:\s*(.*)$',s)
            if not m: continue
            for w in ([m[2]] if m[2] else ch): fr('saintmichel',y,m[1].strip(),w,bool(re.match(r'Grand prix Saint-Michel|Prix du meilleur album|Meilleur album$',m[1])))
        else:
            m=re.match(r'^((?:19|20)\d\d)\s*: (.*)$',s)
            if m: 
                for w in ([m[2]] if m[2] else ch): fr('saintmichel',m[1],re.sub(r'\s*\(\d{4}.*','',h[-1]),w,h[-1].startswith('Grand prix'))
    # ---------- Italia
    r=page('it','Vincitori del premio Attilio Micheluzzi')
    for tb in tabs(r):
        y=yr(heads(tb)[0])
        for g in grid(tb)[1:]:
            if len(g)<2 or not g[1].t: continue
            c=g[0].t; pe=bool(re.search(r'sceneggiatore|disegnatore|copertinista|autore|carriera|editore|Maestro|Riconoscimento|letterista|colorista',c,re.I)); w=g[1].t; q=PAR.match(w); w,ed=(q[1],q[2]) if q else (w,'')
            q=re.match(r'^(.+?),? di (?=[A-ZÉ])(.+)$',w) if not pe else None
            k=re.match(r'^(.+?) (?:per|con) (.+)$',w) if pe else None
            add('micheluzzi',y,c,q[1] if q else k[1] if k else w,q[2] if q else '',ed,g[1].l if not k else None,'it',bool(re.match(r'Miglior (fumetto|romanzo grafico|storia (a fumetti )?)$',c,re.I)),('per '+k[2]) if k else '',pe)
    for g in G('it','Premio Franco Fossati')[1:]: add('fossati',yr(g[0].t),'Premio Franco Fossati (saggistica)',g[3].t,g[2].t,'',g[3].l,'it',True)
    for g in G('it','Premio U Giancu')[1:]:
        for w in re.split(r', | e (?=[A-Z])',g[1].t): add('ugiancu',yr(g[0].t),'Premio U Giancu',w,'','',None,'it',True,'',True)
    for g in G('it','Premio Papersera')[1:]: add('papersera',yr(g[1].t),'Premio Papersera',g[2].t,'','',g[2].l,'it',True,'',True)
    # ---------- Germania
    def cat_year(p,l,t,main,sep=r'^(.+?): (.+)$',only=None,W=r',? (?:für|mit) ',cl=lambda c:c):
        for h,li in lis(l,t):
            y=yr(h[-1]) or yr(h[-2] if len(h)>1 else '')
            if not y or (only and not re.search(only,h[0])): continue
            s,ch=winners(li)
            m=re.match(r'^([^:]{3,110}?)\s*(?:\((?:je )?[\d.]+ ?(?:DM|EUR|Euro)[^)]*\))?\s*:\s*(.*)$',s)
            if not m: continue
            c=cl(m[1].strip()); 
            if len(m[1])>100: continue
            ws=[m[2]] if m[2] and not ch else (ch or [m[2]])
            if any(re.match('Platz 1',w) for w in ws): ws=[re.sub(r'^Platz 1: ','',w) for w in ws if w.startswith('Platz 1')]
            for w in ws: 
                if w: fr(p,y,c,w,bool(re.search(main,c)),lang=l,W=W)
    cat_year('maxmoritz','de','Max-und-Moritz-Preis',r'^Beste[rs]? deutschsprachige[rs]? Comic($|-Künstler|:)|^Beste?r deutschsprachiger Comic|Bester Comic\b|Beste[rs]? deutschsprachige[rs]? Comic-Künstler')
    cat_year('icom','de','ICOM Independent Comic Preis',r'Bester Independent Comic',only='Preisträger')
    cat_year('sondermann','de','Sondermann (Cartoon)',r'^Comic international|^Bester Comic',only='Sondermann-Preis')
    cat_year('ginco','de','GINCO Award',r'Bester Lang-Comic',only='Preisträger')
    cat_year('peng','de','Peng! – Der Münchner Comicpreis',r'Bester (deutscher )?Comic$',only='Preisträger')
    for h,li in lis('de','Rudolph-Dirks-Award'):
        m=re.match(r'^(20\d\d): (.+)$',own(li))
        if m and h[-1]!='':
            q=re.match(r'^(.+?) \((.+?)\)(?:, (.+))?$',m[2])
            if q: add('dirks',m[1],h[-1],q[1],q[2].replace(' / ',', '),q[3] or '',None,'de',False)
            else: fr('dirks',m[1],h[-1],m[2],lang='de',W=r'@@')
    for h,li in lis('de','Comicbuchpreis'):
        m=re.match(r'^(20\d\d): (.+?) für (.+)$',own(li))
        if m and h[0]=='Preisträger': add('comicbuch',m[1],'Comicbuchpreis der Berthold Leibinger Stiftung',m[3],m[2],'',None,'de',True)
    # ---------- Giappone
    def jp(p,y,c,cell,main):
        s=cell.raw if hasattr(cell,'raw') else cell
        for w in s.split('\n'):
            w=w.strip(' ,')
            if not w or re.match(r'No (specific )?award|n/a',w): continue
            m=re.match(r'^(.+?) by (.+)$',w)
            ws=re.split(r' and (?=[A-Z][^&]* by )',w) if w.count(' by ')>1 else [w]
            for k in ws:
                m=re.match(r'^(.+) by (.+)$',k) or re.match(r'^(.+?), (.+)$',k); add(p,y,c,m[1] if m else k,m[2] if m else '','',cell.l if hasattr(cell,'l') and len(s.split('\n'))==1 and len(ws)==1 else None,'en',main)
    for p,t,cols in (('kodansha','Kodansha Manga Award',4),('shogakukan','Shogakukan Manga Award',4)):
        X=G('en',t)
        for g in X[1:]:
            if g[1] and yr(g[1].t):
                for j in range(2,2+cols):
                    if j<len(g) and g[j]: jp(p,yr(g[1].t),X[0][j].t,g[j],True)
    for g in G('en','Shogakukan Manga Award',1)[1:]: jp('shogakukan',yr(g[1].t),'Grand Prize',g[2],True)
    cat_year('tezuka','en','Tezuka Osamu Cultural Prize','Grand Prize',only='Prizes winners',W=r',? for ')
    for g in G('en','Manga Taishō')[1:]:
        if '‡' in g[1].t: add('mangataisho',yr(g[0].t),'Manga Taishō',re.sub(' ?‡','',g[1].t),g[2].t,'',g[1].l,'en',True)
    X=G('en','Kono Manga ga Sugoi!')
    for g in X[1:]:
        for j,c in ((1,'Numero 1, manga maschili'),(2,'Numero 1, manga femminili')): jp('konomanga',yr(g[0].t),c,g[j],True)
    X=G('en','Next Manga Award')
    for g in X[1:]:
        for j in (1,2): jp('nextmanga',yr(g[0].t),X[0][j].t,g[j],True)
    for tb in tabs(page('en','Seiun Award')):
        if heads(tb)[-1]=='Best Comic':
            for g in grid(tb)[1:]:
                if g[1].bg: add('seiun',yr(g[0].t),'Best Comic',re.sub(r'\s*\([^()]*[\u3040-\u9fff][^()]*(\([^()]*\)[^()]*)?\)','',g[1].t),g[2].t,'',g[1].l,'en',True)
    for tb in tabs(page('en','Japan Media Arts Festival')):
        if heads(tb)[-1]=='Manga awards':
            X=grid(tb)
            for g in X[1:]:
                for j in range(1,min(4,len(g))):
                    if g[j]: jp('mediaarts',yr(g[0].t),'Manga: '+X[0][j].t,g[j],j==1) if j==1 or '\n' in g[j].raw else jp('mediaarts',yr(g[0].t),'Manga: '+X[0][j].t,g[j],False)
    for h,li in lis('en','International Manga Award'):
        y=yr(h[-1]); s,ch=winners(li)
        if not y or h[0]!='Winners': continue
        m=re.match(r'^((?:Gold|Silver|Bronze|Special|Encouragement)[^:]*):?\s*(.*)$',s); c=m[1] if m else 'Winner'
        for w in ([m[2]] if m and m[2] else ch if m else [s]):
            w=re.sub(r'\s*\((?!.* by )[A-Z][a-zA-Z\- ]+(?:: [^)]*)?\)','',w); q=re.match(r'^(.+?),? by (.+)$',w)
            add('intmanga',y,c,q[1] if q else w,q[2] if q else '','',None,'en',c.startswith('Gold') or (y<2009 and True))
    for g in G('en','Bungeishunjū Manga Award')[1:]:
        if yr(g[1].t): add('bungeishunju',yr(g[1].t),'Bungeishunjū Manga Award',re.sub(r'\s*\([^()]*[\u3040-\u9fff].*\)','',g[3].t) if len(g)>3 and g[3] and g[3].t else g[2].t,g[2].t if len(g)>3 and g[3] and g[3].t else '','',g[3].l if len(g)>3 and g[3] else None,'en',True,persona=not(len(g)>3 and g[3] and g[3].t))
    X=G('en','Japan Cartoonists Association Award')
    for g in X[1:]:
        for j in range(1,len(g)):
            if g[j] and yr(g[0].t) and X[0][j].t!='Ref.': 
                for w in g[j].raw.split('\n'):
                    w=w.strip(' ,')
                    if not w or w=='n/a': continue
                    m=re.match(r'^(.+?), (.+)$',w); add('jca',yr(g[0].t),X[0][j].t,m[1] if m else w,m[2] if m else '','',None,'en',j==1,persona=not m)
    cat_year('japanexpo','en','Japan Expo Awards',r'Grand Prize|Daruma d.or$',only='Awards',W=r'@@')
    json.dump(lib.R,open(CART+'r_fu2.json','w'),ensure_ascii=False)
    from collections import Counter
    ps=list(dict.fromkeys(x['p'] for x in lib.R))
    for p in ps:
        X=[x for x in lib.R if x['p']==p]; ys=sorted({x['y'] for x in X}); print(p,len(X),ys[0],ys[-1],'mancano',[y for y in range(ys[0],ys[-1]) if y not in ys][:14],'no main',[y for y in ys if not any(x['m'] for x in X if x['y']==y)][:12])
