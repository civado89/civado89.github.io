import subprocess,sys
from lib import *
from passi import esegui
sys.argv=['x']; esegui(open(QUI+'bg.py').read().split("json.dump(R")[0].replace("print(f'","0 and print(f'"),globals(),'bg.py')
from collections import defaultdict
def ot(f):
    s=open(sito(f),errors='replace').read(); s=re.sub(r'(?s)<(script|style|svg|head|noscript)\b.*?</\1>','',s)
    s=re.sub(r'<(br|p|/p|/li|li|/h\d|h\d|/tr|/div|/td|/th|section|/section)\b[^>]*>','\n',s); s=html.unescape(re.sub(r'<[^>]+>','',s)); s=re.sub(r'[ \t\xa0\u200b]+',' ',s); return [x.strip() for x in s.split('\n') if x.strip()]
R[:]=[r for r in R if r['p'] not in('iga','origins','djones','gda','gdr','gra','bos') or (r['p']=='bos') or (r['p']=='gda' and r['y']<2000) or (r['p']=='gra')]
n0=len(R)
# --- IGA ufficiale (titoli/autori da de.wiki dove c'è, più pagine ufficiali 2000-2026)
def iga():
    old=[]
    g=grid(tabs(page('de','International Gamers Award'))[0])
    cat={'GS-MP':'Multiplayer','GS-2P':'Due giocatori','HS':'Simulazione storica','Multiplayer':'Multiplayer','Two Player':'Due giocatori','Solo':'Solitario'}
    seen=set()
    for r in g[1:]:
        if r[3].b and len(r)>5:
            c=cat[r[1].t.split(',')[0]]; y=yr(r[0].t); add('iga',y,c,r[3].t,r[4].t,r[5].t,r[3].l,'de',c=='Multiplayer'); seen.add((y,c))
    for y in range(2021,ANNO+1):
        L=ot(f'iga_{y}.html'); 
        try: i=max(k for k,x in enumerate(L) if 'Gamers Awards' in x)
        except ValueError: i=0
        t=' '.join(L[i:]); 
        for m in re.finditer(r'(Multiplayer|Two[- ]Player|2-Player|Solo) Award\s+for the best (?:multiplayer|two[- ]player|solo[- ]player|2-player|solo) experience\s+(.+?)\s+(?:Designed by|Designers?:?)\s+(.+?)\s*\.?\s*Published by\s+(.+?)(?=\s*20\s*\d\s*\d|\s*©)',t,re.I):
            c={'m':'Multiplayer','t':'Due giocatori','2':'Due giocatori','s':'Solitario'}[m[1][0].lower()]
            if (y,c) not in seen: add('iga',y,c,m[2],m[3].replace(' & ',', '),m[4],None,'en',c=='Multiplayer'); seen.add((y,c))
    ew=grid(tabs(page('en','International Gamers Award'))[0])
    for r in ew[1:]:
        y=yr(r[0].t)
        for j,c in ((1,'Multiplayer'),(2,'Due giocatori'),(3,'Simulazione storica'),(4,'Solitario')):
            if r[j] and r[j].t and (y,c) not in seen: add('iga',y,c,r[j].t,'','',r[j].l,'en',c=='Multiplayer'); seen.add((y,c)); print('IGA da en',y,c,r[j].t)
iga()
# --- Diana Jones
for l in page('en','Diana Jones Award').select('li'):
    m=re.match(r'(\d{4}): (.+)',one(l))
    if not m: continue
    y=int(m[1]); s=m[2]; em='emerg' in ' '.join(heads(l)).lower() or (y>=2021 and l.find_previous('li') and False)
    add('djones',y,'Emerging Designer Program' if em else 'Diana Jones Award',s,'','',link(l),'en',not em)
# --- Gioco dell'anno e GdR ufficiali
for f,p,c in (('gda_albo-doro-gioco-dellanno.html','gda','Gioco dell’Anno'),('gda_albo-doro-gioco-di-ruolo-dellanno.html','gdr','Gioco di Ruolo dell’Anno')):
    L=ot(f); cur=None
    for x in L+['2000 – fine']:
        m=re.match(r'((?:19|20)\d\d)\s*[–-]\s*(.+)',x)
        if m:
            if cur: add(p,cur['y'],c,cur['t'],cur.get('au',''),cur.get('ed') or cur.get('eo',''),None,'it',True)
            cur=dict(y=int(m[1]),t=m[2]) if m[2]!='fine' else None
        elif cur:
            m=re.match(r'(Editore originale|Editore|Distributore Italiano|Autor\w+|Game designer\w*)\s*:\s*(.*)',x,re.I)
            if m:
                k={'e':'eo','d':'ed','a':'au','g':'au'}[m[1][0].lower()]
                if m[2]: cur[k]=re.sub(r' e ',', ',m[2])
for y,t in ((2024,'Simone Luciani'),(2025,'Grégory Grard'),(2026,'Paolo Mori')): add('gda',y,'Board Game Designer of the Year',t,persona=True)
for y,t in ((2013,'Spartaco Albertarelli'),(2014,'Roberto Flaibani'),(2015,'Joe Dever'),(2016,'Beniamino Sidoti'),(2017,'Dario De Toffoli'),(2018,'Renato Genovese'),(2019,'Paolo Parente'),(2020,'Ennio Peres'),(2021,'Gianfranco Fioretta'),(2022,'Yoshitaka Amano'),(2023,'Silvio Negri-Clementi, David Preti'),(2024,'Aleksej Pažitnov, Henk Rogers'),(2025,'Ian Livingstone'),(2026,'Alessio Cavatore')):
    if not any(r['p']=='bos' and r['y']==y and r['z'] for r in R): add('bos',y,'Premio speciale alla carriera',t,persona=True)
# --- Dice Tower
for y in range(2007,2025):
    s=bs4.BeautifulSoup(open(sito(f'dt_{y}.html')).read(),'lxml')
    for h in s.select('h2.section-title'):
        w=h.find_next(class_='BoardGameAwards__winner')
        nx=h.find_next('h2',class_='section-title')
        if not w or (nx and w.sourceline and nx.sourceline and w.sourceline>nx.sourceline and w.find_previous('h2',class_='section-title') is not h): continue
        t=w.select_one('h2.heading'); 
        if not t: continue
        bx=txt(w); d=re.search(r'Designers?:\s*\n(.+?)\n(?:Publishers?:|$)',bx,re.S); pb=re.search(r'Publishers?:\s*\n([^\n]+)',bx)
        c=one(h); add('dicetower',y,c,one(t),re.sub(r'\s*\n\s*',', ',d[1]) if d else '',pb[1] if pb else '',None,'en',c=='Game of the Year')
# --- Origins ufficiale
def orig():
    k=0
    for y in range(1975,2016):
        t=subprocess.run(['pdftotext','-layout',sito(f'origins_{y}.pdf'),'-'],capture_output=True,text=True).stdout.split('\n')
        blk=None; out=[]; cg,cc=31,65
        for l in t:
            if l.startswith('Category'): cg=l.index('Game'); cc=l.index('Company'); continue
            if 'The Academy of Adventure' in l or re.search(r'N\. 5th|academysec|Origins Awards Winners|Annual Ceremony',l): continue
            if not l.strip(): continue
            # segmenti separati da 2+ spazi, assegnati alla colonna più vicina
            if '●' in l: blk=[[],[],[]]; out.append(blk)
            if blk is None: continue
            for m in re.finditer(r'\S+(?: \S+)*',l.replace('●',' ')):
                a=m.start(); j=0 if a<cg-3 else 1 if a<cc-4 else 2; blk[j].append(m[0])
        for b in out:
            c,g,e=[' '.join(x) for x in b]
            c=c.replace('Sci-FI','Sci-Fi')
            if g: add('origins',y,c,g,'',e,None,'en',bool(re.fullmatch(r'Best (Board|Professional|Role-Playing|Family Board) Game|Game of the Year|Board Game of the Year|Best Strategic Game',c,re.I))); k+=1
    M={2016:[('Game of the Year','Codenames','Czech Games Edition'),('Best Board Game','Star Wars: Imperial Assault','Fantasy Flight Games'),('Best Card Game','7 Wonders Duel','Repos Production'),('Best Family Game','Codenames','Czech Games Edition'),('Best Miniatures Game','Star Wars: Armada','Fantasy Flight Games'),('Best Collectible Game','DC Comics Dice Masters: War of Light','WizKids'),('Best Role-Playing Game','Star Wars: Force and Destiny','Fantasy Flight Games'),('Best Game Accessory','Terrain Tiles','Lost Battalion Games'),('Fan Favorite Game Accessory','Castle Panic: The Dark Titan','Fireside Games')],
     2017:[('Game of the Year','Scythe','Stonemaier Games'),('Best Board Game','Scythe','Stonemaier Games'),('Best Card Game','Mystic Vale','Alderac Entertainment Group'),('Best Family Game','Happy Salmon','North Star Games'),('Best Miniatures Game','Warhammer 40,000 Kill Team','Games Workshop'),('Best Collectible Game','Pokémon XY - Steam Siege','The Pokémon Company'),('Fan Favorite Collectible Game','Magic the Gathering: Kaladesh Booster','Wizards of the Coast'),('Best Role-Playing Game','No Thank You, Evil!','Monte Cook Games'),('Fan Favorite Role-Playing Game','Star Wars: Edge of the Empire','Fantasy Flight Games'),('Best Game Accessory','Blood Rage Organizer','The Broken Token')],
     2018:[('Game of the Year','Gloomhaven','Cephalofair'),('Best Board Game','Gloomhaven','Cephalofair'),('Best Card Game','Ex Libris','Renegade Game Studios'),('Fan Favorite Card Game','Hero Realms','White Wizard Games'),('Best Miniatures Game','Warhammer 40,000 8th Edition','Games Workshop'),('Best Collectible Game','Star Wars Destiny: Awakenings Booster Pack','Fantasy Flight Games'),('Best Family Game','Azul','Plan B Games'),('Best Role-Playing Game','Adventures in Middle-earth','Cubicle 7'),('Fan Favorite Role-Playing Game','Starfinder','Paizo'),('Best Role-Playing Game Supplement','Dungeons & Dragons: Xanathar’s Guide to Everything','Wizards of the Coast')]}
    for y,L in M.items():
        for c,t,e in L: add('origins',y,c,t,'',e,None,'en',c in('Game of the Year','Best Role-Playing Game','Best Board Game'))
    for y in (2022,2023,2024):
        t=subprocess.run(['pdftotext','-layout',sito(f'origins_{y}.pdf'),'-'],capture_output=True,text=True).stdout.split('\n'); c=None; cur=None; items=[]
        for l in t:
            if not l.strip() or 'ORIGINS AWARD' in l: continue
            if '•' in l: items.append([c,l.replace('•','').strip()])
            elif l.startswith('      ') and items: items[-1][1]+=(' ' if not items[-1][1].endswith('-') else '')+l.strip()
            else: c=l.strip().rstrip(')') if not l.strip().endswith('Group)') else l.strip()
        for c,x in items:
            m=re.match(r'(.+?)\s*\(((?:[^()]|\([^()]*\))*)\)?$',x)
            add('origins',y,c,m[1] if m else x,'',m[2].rstrip(')') if m else '',None,'en',c in('Best heavy strategy game','Board Games - Strategy','Best role-playing game core product','RPG Core','Retailer Game of the Year'))
    L=ot('origins.html'); i=L.index('Co-Op / Solo Game'); ya=int(re.search(r'Annual Winners \((\d{4})\)',' '.join(L))[1])
    S=[('Co-Op / Solo Game',3),('Gateway Game',3),('Light Strategy Game',3),('Party Game',3),('Heavy Strategy Game',3),('Fixed Constructible Game',3),('Randomized Constructable Game',3),('Miniatures Game',2),('Miniature',2),('Miniature Paints / Hobby Accessory',3),('RPG Core Product',3),('RPG Supplement',3),('Fan Favorite',3)]
    for c,n in S:
        j=L.index(c,i); v=L[j+1:j+1+n]; add('origins',ya,c,v[0],v[2] if n>2 else '',v[1],None,'en',c in('Heavy Strategy Game','RPG Core Product'))
orig()
# autori Origins da de.wiki
def norm(s): return re.sub(r'[^a-z0-9]','',re.sub(r'\(.*?\)','',s.lower()).replace('the ',''))
RR=list(R); R.clear()
exec("\n".join(l for l in open(QUI+'bg.py').read().split('\n')[-12:] if not l.startswith(('json.dump','T(')) ))
A={}
for r in R: A.setdefault(norm(r['t']),(r['au'],r['l']))
R[:]=RR
for r in R:
    if r['p']=='origins':
        a=A.get(norm(r['t']))
        if a: r['au']=r['au'] or a[0]; r['l']=a[1]
# --- Planszowa Gra Roku: 2025 dal sito
for c,t in zip(['Gra Roku dla Dzieci','Gra Roku dla Całej Rodziny','Gra Roku Średniozaawansowana','Gra Roku Ekspercka','Gra Roku dla Dwóch Osób','Gra Roku Imprezowa','Gra Roku Przygodowa'],['Toriki','Mycelia','Piraci z Maracaibo','Voidfall','Władca Pierścieni: Pojedynek o Śródziemie','Survive the Island','Fateforge: Kroniki Kaan']): pass
# --- ENNIE
for y in range(2001,ANNO+1):
    r=page('en',f"{y} {'ENNIE' if y>2021 else 'ENnie'} Award winners"); t=tabs(r)[0]; g=grid(t)
    h=[c.t for c in g[0]]; two=len(g[0])>3
    for row in g[1:]:
        if len(row)<2 or not row[1] or row[0].t=='Category' : continue
        c=row[0].t; mm=bool(re.match(r'Product of the Year|Best Game$|Best Product',c,re.I))
        if two: add('ennie',y,c,row[1].t,'',row[2].t if row[2] else '',row[1].l,'en',mm)
        else:
            for x in row[1].raw.split('\n'):
                m=re.match(r'(.+?)\s*\(([^()]+)\)$',x) or re.match(r'(.+), ([^,]+)$',x)
                add('ennie',y,c,m[1] if m else x,'',m[2] if m else '',row[1].l,'en',mm)
# --- Golden Geek
for i,t in enumerate(tabs(page('en','Golden Geek Award'))):
    g=grid(t); ys=[yr(c.t) for c in g[0]]
    for row in g[1:]:
        c=re.sub(r' Winner$','',row[0].t)
        for j in range(1,len(row)):
            if row[j] and j<len(ys) and ys[j]: 
                p='goldengeek'
                add(p,ys[j],c,row[j].t,'','',row[j].l,'en',c.startswith('Game of the Year'))
W=tabs(page('en','List of Game of the Year awards (board games)'))
def W4(i,p,c,main,ed=3):
    for r in grid(W[i])[1:]:
        if len(r)>3: add(p,yr(r[0].t),c,r[1].t,r[2].t,r[ed].t,r[1].l,'en',main)
for i,c in enumerate(['Early Gamers','Casual Games','Strategy Games','Complex Games']): W4(i,'atta',c,i>=2)
W4(5,'bgq','Game of the Year',True)
for r in grid(W[7])[1:]:
    if len(r)>4: add('diamondclimber',yr(r[0].t),r[1].t,r[2].t,r[3].t,r[4].t,r[2].l,'en',r[1].t=='Game of the Year')
for y,t in ((2016,'Mombasa'),(2017,'Great Western Trail'),(2018,'Gaia Project'),(2019,'Underwater Cities'),(2020,'Crystal Palace'),(2021,'Beyond the Sun'),(2022,'Ark Nova'),(2023,'Marrakesh'),(2024,'Darwin’s Journey'),(2025,'SETI'),(2026,'Ada’s Dream')): add('diamant',y,'Diamant d’Or',t,main=True)
for r in grid(W[17])[1:]:
    if yr(r[0].t)<2001: add('sdj',yr(r[0].t),'Sonderpreis Kinderspiel (1989-2000)',r[1].t,r[2].t,r[3].t,r[1].l,'en')
for i,t in enumerate(tabs(page('en','Charles S. Roberts Award'))):
    if i in(14,15,16,17): continue
    g=grid(t); h=[c.t for c in g[0]]; gi=h.index('Game'); c=re.sub(r'^.*?– ','',heads(t)[-1],count=1); di=[k for k in range(1,4) if k!=gi and h[k]!='Company' and h[k]!='Publisher'][0]
    for r in g[1:]:
        if len(r)>3 and r[gi]: add('csr',yr(r[0].t),c,r[gi].t,r[di].t,r[3].t,r[gi].l,'en',bool(re.search('Professional Game|Strategic Game|World War Two Game|20th century',c)))
# BGG Hall of Fame 2025
hof=[one(h) for h in page('es','Salón de la Fama de BoardGameGeek').select('h3')]; print('HoF',len(hof),hof[-5:], [one(h) for h in page('es','Salón de la Fama de BoardGameGeek').select('h2')])
# boardgameoftheyear.org
for y in range(2018,ANNO+1):
    L=ot(f'bgyh_{y}.html'); i=next(k for k,x in enumerate(L) if x.startswith('Rank') and x.endswith('1') or x=='Rank'); print(y,L[i:i+6])
# Essener Feder
for l in page('de','Essener Feder').select('li'):
    m=re.match(r'(\d{4})\s*[–-]\s*(.+?)\s*(?:\(([^()]*)\))?$',one(l))
    if m:
        a=(m[3] or '').split(';'); add('feder',int(m[1]),'Miglior regolamento',m[2],a[0] if len(a)>1 else '',a[-1],link(l),'de',True)
for l in page('en','Indie RPG Awards').select('h3 ~ ul li, li'):
    h=heads(l); 
    if h and re.fullmatch(r'20\d\d',h[-1]):
        m=re.match(r'(.+?): (.+?)(?: by (.+))?$',one(l))
        if m: add('indierpg',int(h[-1]),m[1],m[2],m[3] or '','',link(l),'en',m[1].startswith('Indie Game of the Year'))
json.dump(R,open(CART+'r_bg.json','w'),ensure_ascii=False)
print(len(R))
