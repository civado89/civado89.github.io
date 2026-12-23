# fumetti, terza parte: USA minori, Canada, UK, Spagna, Brasile, Nord Europa, Benelux
from lib import *
import lib
from fu1 import en,isp
from fu2 import G,lis,own,winners,fr
import copy
def llink(e):
    """link dell'opera: dentro corsivo o virgolette, altrimenti il primo"""
    i=e.find('i')
    return link(i) if i is not None else None
def setl(n0,l,lang):
    for r in lib.R[n0:]:
        if not r['l'] and not r['z'] and l: r['l']=lang+':'+l
Y=re.compile(r'^((?:19|20)\d\d)\s*(?:[:–—-]\s*)?(.*)$',re.S)
def ylist(p,l,t,skip=r'External|See also|References|Sources|Further|Overview|Enlaces|Véase',cat=lambda h:h[-1],main=lambda c:False,persona=None,W=None,f=None):
    for h,li in lis(l,t):
        if re.search(skip,' / '.join(h)): continue
        s=own(li); m=Y.match(s)
        if not m: continue
        c=re.sub(r'\s*\((new in|since|\d{4}|up to)[^)]*\)','',cat(h)).strip(); w=m[2]; ch=[own(x) for x in li.find_all('li')]
        items=[(w,li)]
        if (not re.sub(r'\(?(tie|ex aequo|empate)\)?:?','',w,flags=re.I).strip(' :,')) and ch: items=[(own(x),x) for x in li.find_all('li')]
        for w,e in items:
            w=re.sub(r'^\((tie|ex aequo|empate)\)\s*:?','',w,flags=re.I).strip(' ,')
            if re.match(r'NO WINNER|n\.a|desierto|ningun|no se|–$|Inga|no conced|desert',w,re.I) or not w: continue
            n0=len(lib.R)
            if f: f(p,m[1],c,w,bool(main(c)))
            else: en(p,m[1],c,w,bool(main(c)),persona(c) if callable(persona) else persona,l)
            x=copy.copy(e); [u.decompose() for u in x.find_all(['ul','ol'])]
            setl(n0,llink(x),l)
def forp(p,y,c,w,main,W=r',? (?:for|por|per|för) '):
    """Persona for Opera (editore) -> record opera con autore"""
    ed='';m=re.match(r'^(.*?)\s*\(([^()]*(?:\([^()]*\)[^()]*)?)\)\.?$',w)
    if m and m[1]: w,ed=m[1],m[2]
    m=re.match(r'^(.+?)'+W+r'(.+)$',w)
    if m: add(p,y,c,m[2],m[1],ed,None,'en',main)
    else: add(p,y,c,w,'',ed,None,'en',main,'',True)
if __name__=='__main__':
    # ---- Ignatz
    for T in tabs(page('en','Ignatz Awards')):
        h=heads(T)
        if 'Outstanding' not in h[-1] and 'Promising' not in h[-1]: continue
        g=grid(T); H=[x.t for x in g[0]]
        def ix(*k): return next((i for i,x in enumerate(H) if x.split('(')[0] in k),None)
        it=ix('Work','Title','Comic','Series'); ia=ix('Author','Editor','Creator','Artist','Creators'); ie=ix('Publisher')
        for r in g[1:]:
            if len(r)<len(H): r+=[r[-1]]*(len(H)-len(r))
            y=yr(r[0].t); c=h[-1]; pe=bool(re.search('Artist|Promising',c))
            a=r[ia].t if ia is not None and r[ia] else ''; t=r[it].t if it is not None and r[it] else ''; e=r[ie].t if ie is not None and r[ie] else ''
            if pe: add('ignatz',y,c,a or t,'',e,None,'en',False,'per '+t if t and a else '',True)
            else: add('ignatz',y,c,t or a,a if t else '',e,r[it].l if it is not None else None,'en',c=='Outstanding Graphic Novel')
    # ---- Ringo
    for T in tabs(page('en','Ringo Awards')):
        h=heads(T); g=grid(T); H=[x.t for x in g[0]]; nom=any(r[1] and r[1].bg for r in g[1:]) 
        for r in g[1:]:
            if len(r)<len(H): r+=[r[-1]]*(len(H)-len(r))
            if nom and not r[1].bg: continue
            c=h[-1].replace('[Fan]','Fan'); y=yr(r[0].t)
            if h[-2]=='Works':
                d=dict(zip(H,r)); t=r[1].t; au=d.get('Author',d.get('',d.get('Author/Publisher',None))); ed=d.get('Publisher')
                add('ringo',y,c,t,au.t if au and au is not ed else '',ed.t if ed else '',r[1].l,'en',c in('Best Series','Best Original Graphic Novel'))
            else: add('ringo',y,c,r[1].t,'',r[3].t if h[-2]=='Characters' else '',None,'en',False,('da '+r[2].t) if h[-2]=='Characters' else '',True)
    # ---- tabelle semplici con sfondo ai vincitori
    for r in G('en','Hugo Award for Best Graphic Story or Comic',0)[1:]:
        if r[1].bg: add('hugocomic',yr(r[0].t),'Best Graphic Story or Comic',r[1].t,r[2].t,r[3].t,r[1].l,'en',True)
    for r in G('en','Hugo Award for Best Graphic Story or Comic',1)[1:]:
        if r[2].bg: add('hugocomic',yr(r[1].t),'Retro Hugo: Best Graphic Story',r[2].t,r[3].t,r[4].t,r[2].l,'en',False,'per il '+r[0].t.strip('*'))
    for r in G('en','Nebula Award for Best Comics',0)[1:]:
        if r[2].bg: add('nebulacomic',yr(r[0].t)+1,'Best Comics',r[2].t,r[1].t,r[3].t,r[2].l,'en',True,'anno di pubblicazione '+r[0].t)
    for r in G('en','Bram Stoker Award for Best Graphic Novel',1)[1:] if False else grid(page('en','Bram Stoker Award for Best Graphic Novel').select('table')[1])[1:]:
        if len(r)>2 and r[2] and r[2].bg: add('stoker',yr(r[0].t)+1,'Superior Achievement in a Graphic Novel',r[2].t,r[1].t,'',r[2].l,'en',True,'anno di pubblicazione '+r[0].t[:4])
    for T in page('en','GLAAD Media Award for Outstanding Comic Book').select('table.wikitable'):
        h=heads(T)
        if not re.match(r'\d{4}s',h[-1]): continue
        for r in grid(T)[1:]:
            if len(r)>3 and r[1] and '‡' in r[1].t: add('glaad',yr(r[0].t),'Outstanding Comic Book',r[1].t,r[2].t,r[3].t,r[1].l,'en',True)
    for T in page('en','Dwayne McDuffie Award for Diversity in Comics').select('table')[1:2]:
        for r in grid(T)[1:]:
            if len(r)>3 and r[1] and r[1].bg=='#faeb86' and yr(r[0].t): add('mcduffie',yr(r[0].t),'Diversity in Comics',r[1].t,', '.join(dict.fromkeys(x for x in(r[2].t,r[3].t) if x)),'',r[1].l,'en',True)
    for T in tabs(page('en','Los Angeles Times Book Prize')):
        if 'Graphic Novel/Comics' in heads(T):
            for r in grid(T)[1:]: add('latimes',yr(r[0].t)+1,'Graphic Novel/Comics',r[2].t,r[1].t,r[3].t,r[2].l,'en',True,'anno di pubblicazione '+r[0].t[:4])
    for r in grid(page('en','Pulitzer Prize for Illustrated Reporting and Commentary').select('table')[1])[1:]:
        if len(r)>2 and 'No award' not in r[1].t: 
            y=yr(r[0].t); n=re.sub(r'^"|"$','',r[3].t) if len(r)>3 and r[3] else ''
            add('pulitzer',y,'Illustrated Reporting and Commentary' if y>=2022 else 'Editorial Cartooning',r[1].t,'','',None,'en',True,'per '+r[2].t+('. '+n if n and len(n)<200 else ''),True)
    add('pulitzer',1992,'Special Citation','Maus','Art Spiegelman','Pantheon','Maus','en',True)
    # ---- elenchi in inglese
    def rub(p,y,c,w,main):
        m=re.match(r'^(.+?)(?:, | \()(.+?)\)?$',w); add(p,y,c,m[1] if m else w,'','',None,'en',main,'per '+m[2] if m else '',True)
    ylist('reuben','en','Reuben Award',skip=r'Other awards|See|Ref|Ext|Silver|History',cat=lambda h:'Reuben Award (Cartoonist of the Year)',main=lambda c:True,f=rub)
    ylist('reuben','en','National Cartoonists Society Division Awards',f=rub)
    P=re.compile('Hall of Fame|Retailer|Maple|Publisher|Achievement')
    def shu(p,y,c,w,main):
        if P.search(c): add(p,y,c,re.sub(r'\s*\(\d{4}[–-](\d{4})?\)','',w),'','',None,'en',False,'',True)
        elif re.search(' by ',w) and not re.search(' for ',w): en(p,y,c,re.sub(r'\(([^()]+)\) by (.+)$',r'by \2 (\1)',w),main,False)
        else:
            m=re.match(r'^(.+?),? for (.+)$',w); add(p,y,c,m[1] if m else w,'','',None,'en',main,'per '+m[2] if m and len(m[2])<220 else '',True)
    for h,li in lis('en','Joe Shuster Award'):
        if 'Hall of Fame Inductees' in h[-1]:
            y=yr(own(li))
            for x in li.find_all('li'): shu('shuster',y,'Canadian Comic Book Creator Hall of Fame',own(x),False)
    ylist('shuster','en','Joe Shuster Award',skip='External|See also|References|Inductees|Resources|cited',main=lambda c:c.startswith('Outstanding Cartoonist'),f=shu)
    def dw(p,y,c,s):
        mn='Best Book' in c or c=='Best Book'; 
        m=re.match(r'^(.+?),? for (.+)$',s)
        if re.search('Spotlight|Nipper|Emerging',c) and not re.search(' by ',s): add(p,y,c,m[1] if m else re.sub(r'\s*\([^)]*\)$','',s),'','',None,'en',False,'per '+m[2] if m else '',True)
        else: en(p,y,c,s,mn,False)
    pg=page('en','Doug Wright Award')
    for li in pg.find_all('li'):
        s=own(li)
        if not s.startswith('WINNER'): continue
        h=heads(li); y=next((yr(x) for x in reversed(h) if re.match(r'\d{4}',x)),None); c=h[-1]
        if re.match(r'\d{4}',c):
            q=li.find_parent('ul').find_previous(['p','dt','b','h4','h5']); c=txt(q) if q else 'Best Book'
        c=re.sub(r'\s*\(aka.*?\)|^The [A-Z]\w+( \w+)?: |^The ','',c.strip(' :')); n0=len(lib.R); dw('dougwright',y,c,re.sub(r'^WINNER\s*[-–:]?\s*','',s)); setl(n0,llink(li),'en')
    # Alley
    def alley(p,y,c,w,main):
        ed='';m=re.match(r'^(.*?)\s*\(([^()]*)\)\.?$',w); s=w
        if m and m[1]: s,ed=m[1],m[2]
        s=re.sub(r'^Winner:\s*','',s).split('; 2nd')[0].split('; second')[0]
        pe=bool(re.search(r'Editor|Writer|Artist|Inker|Penc|Hall of Fame|Letterer|Colorist|Cartoonist|Hero|Villain|Character|Group\b(?!.*Title)|Creator',c)) and not re.search('Title|Book|Story|Strip|Comic\\b',c)
        add(p,y,c,s,'',ed,None,'en',main,'',pe)
    for h,li in lis('en','Alley Award'):
        if h[0]!='Winners' or not re.match(r'\d{4}',h[-1]): continue
        m=re.match(r'^(.+?)\s+[-–—]\s+(.+)$',own(li))
        if not m: continue
        n0=len(lib.R); alley('alley',yr(h[-1]),m[1],m[2],bool(re.search('Best Comic Book of the Year|Best Regularly Published Comic Book|Best (Adventure|Super Hero Group) Title$|^Adventure Book with|Best Adventure Hero Comic Book',m[1]))); setl(n0,llink(li),'en')
    # Shazam
    for h,li in lis('en','Academy of Comic Book Arts'):
        if len(h)<2 or h[0]!='Shazam Awards' or not re.match(r'\d{4}',h[-1]): continue
        m=re.match(r'^([^:]+):\s*(.+)$',own(li))
        if not m or re.match(r'n\.a',m[2]): continue
        c,w=m[1],m[2]; pe=bool(re.search('Writer|Artist|Pencil|Inker|Letterer|Colorist|New Talent|Hall of Fame|Superior',c)); ed=''
        k=re.match(r'^(.*?)\s*\(([^()]*)\)\.?$',w)
        if k and k[1]: w,ed=k[1],k[2]
        k=re.match(r'^(.+?),? by (.+?)(?:, ([^,]+#.*))?$',w)
        n0=len(lib.R)
        if pe or not k: add('shazam',yr(h[-1]),c,w,'',ed,None,'en','Continuing Feature' in c,'',pe)
        else: add('shazam',yr(h[-1]),c,k[1],k[2],(k[3]+', ' if k[3] else '')+ed,None,'en',False)
        setl(n0,llink(li),'en')
    # CBG, Glyph, National Comics Awards, British Comic Awards
    PE=re.compile(r'Editor|Writer|Artist|Inker|Letterer|Colorist|Painter|Character|Publisher|Talent|Rising|Career|Hall of Fame|Roll of Honour|Individual')
    def gen(p,y,c,w,main):
        pe=bool(PE.search(c))
        if pe:
            m=re.match(r'^(.+?)(?:,? for |, )(.+)$',re.sub(r'\s*\([^()]*\)$','',w)); add(p,y,c,m[1] if m else w,'','',None,'en',False,'per '+m[2] if m and len(m[2])<200 else '',True)
        else:
            m=re.match(r'^([^,]+?(?:, Vol[^,]*)?), (?!by |edited )(.+?)$',w) if p=='glyph' else None
            if m: add(p,y,c,m[1],re.sub(r'(, | )(writer/artist|writer and artist|writer|artists?|illustrator|editors?|translators?|creator)s?\b','',m[2]).replace(';',','),'',None,'en',main)
            else: en(p,y,c,re.sub(r"^Int'l:\s*|^British:\s*",'',w),main,False)
    ylist('cbg','en',"Comics Buyer's Guide Fan Awards",main=lambda c:c=='Favorite Comic Book',f=gen)
    ylist('glyph','en','Glyph Comics Awards',main=lambda c:c=='Story of the Year',f=gen)
    n0=len(lib.R)
    for h,li in lis('en','National Comics Awards'):
        m=Y.match(own(li)); c=h[-1]
        if h[0] not in('Awards',) or not m: continue
        w=m[2]; ch=[own(x) for x in li.find_all('li')]
        two=ch and re.match(r"(British|Int'l)",ch[0]); L=ch if two or (not w.strip(': ')) or 'tie' in w else [w]
        for x in L: gen('ncauk',m[1],c+(' (internazionale)' if x.startswith("Int'l") else ''),re.sub(r'^\(tie\):?','',x),c.startswith('Best Comic') and 'story' not in c.lower() and 'Strip' not in c)
    ylist('bca','en','British Comic Awards',main=lambda c:c=='Best Book',f=gen)
    # Sproing, Sophie Castille
    ylist('sproing','en','Sproing Award',main=lambda c:'Norwegian' in c,f=forp)
    for T in tabs(page('en','Sophie Castille Awards')):
        c=heads(T)[-1]
        for r in grid(T)[1:]:
            m=re.match(r'^(.+?), for (.+?)\s*(?:\(([^()]*)\))?[,\s]*[Oo]riginal work.*$|^(.+?), for (.+?)(?:\((.+?)\))?$',r[1].raw.replace('\n',' '))
            if m: add('castille',yr(r[0].t),'Traduzione in '+c,m[2] or m[5],(m[1] or m[4])+' (traduzione)',m[3] or m[6] or '',None,'en',c=='English')
    # ---- Spagna
    from fu3es import *
    spagna(ylist,forp)
    # ---- Svezia, Finlandia, Paesi Bassi, Belgio
    def sv(p,y,c,w,main):
        w=re.sub(r',? (?:svensk text|översättning|övers\.).*$','',w); m=re.match(r'^(.+) av (.+)$',w)
        add(p,y,c,m[1] if m else w,m[2] if m else '','',None,'sv',main,'',not m)
    ylist('urhunden','sv','Urhunden',skip='Se även|Vidare|Käll|Externa|Ref',main=lambda c:c=='Svenska album',f=lambda *a:sv(*a))
    def ad(p,y,c,w,main):
        m=re.match(r'^([^;]+)(?:; (.+))?$',w)
        if not m: m=[w,w,None]
        if 1:
            m2=re.match(r'^(.+?), ([A-Z][A-Za-z ]+)$',m[1].strip()); add(p,y,c.replace(' [or comic book]',''),m2[1] if m2 else m[1],'','',None,'en',main,'per '+re.sub(r'^\(|\)$','',m[2]) if m[2] else '',True)
    seen=set(); n0=len(lib.R)
    ylist('adamson','en','Adamson Awards',f=lambda p,y,c,w,mm: ad(p,y,c,w,True)); seen={(r['y'],r['c'][:7]) for r in lib.R[n0:]}
    for h,li in lis('sv','Adamsonstatyetten'):
        m=Y.match(own(li))
        if not m or 'iplom' in h[-1]: continue
        c={'Svenska serieskapare':'Best Swedish Comic-Strip Cartoonist','Utländska serieskapare':'Best International Comic-Strip Cartoonist'}.get(h[-1],h[-1])
        if (int(m[1]),c[:7]) in seen or re.match('Inga|Ingen',m[2]): continue
        add('adamson',m[1],c,m[2],'','',None,'sv',c.startswith('Best'),'',True)
    ylist('puupaahattu','fi','Puupäähattu',skip='Lähteet|Katso',cat=lambda h:'Puupäähattu',main=lambda c:True,f=lambda p,y,c,w,mm:rub(p,y,c,w,mm))
    for r in G('fi','Sarjakuva-Finlandia')[1:]: add('sarjakuvafin',yr(r[0].t),'Sarjakuva-Finlandia',r[2].t,r[1].t,r[3].t,r[2].l,'fi',True)
    for r in grid(page('nl','Stripschapprijs').select('table')[1])[1:]:
        if len(r)>1: add('stripschap',yr(r[0].t),'Stripschapprijs',r[1].t,'','',None,'nl',True,'',True)
    for r in grid(page('nl','Bronzen Adhemar').select('table')[1])[1:]:
        if len(r)>1: add('adhemar',yr(r[0].t),'Bronzen Adhemar',re.sub(r', tekenaar.*|\s*\(.*','',r[1].t),'','',None,'nl',True,(re.search(r'\((.+)\)',r[1].t) or ['',''])[1],True)
    for r in G('nl','Willy Vandersteenprijs')[1:]: add('vandersteen',yr(r[0].t),'Willy Vandersteenprijs',r[1].t,r[2].t,'',r[1].l,'nl',True)
    # ---- Brasile
    brasile()
    for r in lib.R:
        for k in('t','au','ed','n'): r[k]=re.sub(r'\s+',' ',r[k]).strip()
    D=[];s=set()
    for r in lib.R:
        k=(r['p'],r['y'],r['c'],r['t'])
        if k not in s: s.add(k); D.append(r)
    json.dump(D,open(CART+'r_fu3.json','w'),ensure_ascii=False)
    from collections import defaultdict
    q=defaultdict(list); [q[r['p']].append(r) for r in D]
    for p,v in q.items(): print(p,len(v),min(r['y'] for r in v),max(r['y'] for r in v),'main',sum(r['m'] for r in v),'z',sum(r['z'] for r in v),'cat',len({r['c'] for r in v}))
