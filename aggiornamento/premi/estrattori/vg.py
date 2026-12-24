import sys
from lib import *
import lib
PERS=re.compile(r'\b(Perform(er|ance)|Athlete|Player of|Players? Award|Gamer\b|Person(ality|a)?\b|Voice|Voz|Actor|Actress|Fellow|Lifetime|Icon Award|Trending|Creator|Streamer|Composer|Designer of|Coach|Host|Pioneer|Ambassador|Hall of Fame|Studio|Developer|Publisher|Company|House of|Programmer|Entwickler\b|Publisher|Cast\b|Team of|Esports Team|Retailer|Shop|Legend Award|Industry|Special Award|Visionary|Vanguard|Carriera|Honou?r|Contribution|Global Gaming Citizen|Game Changer|Personalit)',re.I)
JUNK=re.compile(r'Retailer|Hardware|Web ?site|Magazine of|Best Ad\b|Cover Athlete|Entertainment Site|News/Information|Dealer|marketing|PR$|Cosplay|Gaming (Fun Stuff|Peripheral)|Trailer|Streaming|Esports (Host|Coach|Event|Moment)|Event of',re.I)
def split(s):
    s=re.sub(r'[‡†*]','',s).strip()
    m=re.match(r'^(.{2,}?)\s*\(([^()]*(?:\([^()]*\))?[^()]*)\)\s*(?:—.*|–.*)?$',s)
    m2=re.match(r'^(.{2,}?)\s+[–—-]\s*(.+)$',s)
    if m2 and not (m and len(m[1])<=len(m2[1])): 
        t,a=m2[1],m2[2]
        return t.strip(),a.strip()
    if m: return m[1].strip(),m[2].strip()
    return s,''
def ownli(li):
    """testo proprio del li senza le liste annidate"""
    import copy
    x=copy.copy(li)
    for u in x.find_all(['ul','ol']): u.decompose()
    return x
def put(p,y,cat,e,main=None,lang='en',rev=False):
    s=e if isinstance(e,str) else one(e)
    cat=re.sub(r',? in association with.*|\s*\(fan.*?\)','',cat).strip(' :')
    if JUNK.search(cat): return
    pe=bool(PERS.search(cat)) and not re.search(r'Developer.s Choice|Players? Award|Special',cat)
    t,a=split(s)
    if rev and a: t,a=a,t
    if main is None: main=bool(re.match(r'^(the )?["“\']?(overall |ultimate )?(game|interactive title|videogame|video game) of the year["”\']?( award)?$|^best game$|^best video game$|^best of show$|^ultimate game',cat,re.I))
    add(p,y,cat,t,a,'',None if isinstance(e,str) else link(e),lang,main,persona=pe)
def ceremony(p,y,r,skip=r'Nominations|Multiple|Games with|Ceremonies|Presenters|Statistics',tb=None,lang='en',allw=False,main=None):
    n0=len(lib.R)
    for t in (tb or [x for x in r.select('table.wikitable')]):
        h=' / '.join(heads(t))
        if re.search(skip,h.split(' / ',1)[-1] if ' / ' in h else h): continue
        prev=None; seen=set()
        for tr in [q for q in t.find_all('tr') if q.find_parent('table') is t]:
            cs=tr.find_all(['td','th'],recursive=False)
            if not any(c.find('li') for c in cs):
                if cs and not any(c.name=='td' and not c.find(['b']) for c in cs) : prev=[one(c) for c in cs]
                elif cs: prev=[one(c) for c in cs]
                continue
            for i,c in enumerate(cs):
                if id(c) in seen: continue
                ul=c.find('ul')
                if not ul: continue
                cat=''
                for z in ul.previous_siblings:
                    q=one(z) if hasattr(z,'name') and z.name else str(z).strip()
                    if q: cat=q; break
                if not cat and c.name=='td' and i>0 and not cs[0].find('li') and len(cs)==2: cat=one(cs[0])
                if not cat and prev and i<len(prev): cat=prev[i]
                if not cat: continue
                cat=re.sub(r'\[.*?\]','',cat)
                lis=ul.find_all('li',recursive=False)
                w=[l for l in lis if ownli(l).find('b') or '‡' in one(ownli(l))]
                if not w: w=lis[:1]
                if allw: w=lis
                for l in w: put(p,y,cat,ownli(l),lang=lang,main=main)
    return len(lib.R)-n0
# --- cerimonie
for y in range(2014,ANNO+1): print('tga',y,ceremony('tga',y,page('en',f'The Game Awards {y}')))
o=lambda n:f"{n}{'th' if 10<=n%100<=20 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th')}"
BY={1:2004,2:2005,3:2006,4:2007,5:2009}
for n in range(1,ANNO-2004+1): 
    y=BY.get(n,2004+n); print('bafta',n,y,ceremony('bafta',y,page('en',f'{o(n)} British Academy Games Awards')),end='; ')
print()
for n in range(1,30):
    t=f"{o(n)} Annual {'Interactive Achievement' if n<16 else 'D.I.C.E.'} Awards"; print('dice',n,ceremony('dice',1997+n,page('en',t)),end='; ')
print()
for p,t in (('pegases','Pégases'),('ceega','Central & Eastern European Game Awards'),('spilprisen','Spilprisen'),('steam','The Steam Awards')):
    r=page('en',t)
    for tb in tabs(r):
        y=yr(heads(tb)[-1]); 
        if y and not re.search('Most|Records',' '.join(heads(tb))): ceremony(p,y,r,tb=[tb])
r=page('en','Canadian Game Awards')
for tb in tabs(r):
    h=heads(tb); y=yr(h[-1])
    if h[0]!='Winners' or not y: continue
    for g in grid(tb)[1:]:
        if len(g)<2: continue
        l=g[1].e.find('li'); e=ownli(l) if l else g[1].e
        put('canadian',y,g[0].t+(' (Indie Awards)' if 'Indie' in h[1] else ''),e)
# --- tabelle Award/Winner
r=page('en','Golden Joystick Awards')
for tb in tabs(r):
    y=yr(heads(tb)[-1]); y=1997 if heads(tb)[-1]=='1996/1997' else y
    for g in grid(tb)[1:]:
        if len(g)<2 or not g[0].t: continue
        put('joystick',y,g[0].t,g[1].e,main=bool(re.search(r'(^|ultimate )game of the year',g[0].t,re.I)))
r=page('en','Spike Video Game Awards')
for tb in tabs(r)[:11]:
    y=yr(heads(tb)[-1])
    for g in grid(tb)[1:]:
        if len(g)<2: continue
        put('vga',y,g[0].t,re.sub(r', (?=[A-Z])',' – ',g[1].t,count=1) if re.search('Studio|Character|Voice|Perf|Badass|Cast',g[0].t) else g[1].e)
r=page('en','New York Game Awards')
for tb in tabs(r)[1:]:
    y=yr(heads(tb)[-1])
    for g in grid(tb)[1:]: put('nyga',y,g[0].t,g[1].e,main='Big Apple' in g[0].t)
r=page('en','Fun & Serious Game Festival')
for tb in tabs(r)[1:]:
    y=yr(heads(tb)[-1])
    for g in grid(tb)[1:]: put('funserious',y,g[0].t,g[1].e,main=g[0].t.lower().startswith('game of the year'))
r=page('en','Independent Games Festival')
for tb in tabs(r)[1:]:
    h=heads(tb)[-1]; cat=re.sub(r'\s*\(\d{4}.*','',h)
    G=grid(tb); hd=[c.t for c in G[0]]
    for g in G[1:]:
        y=yr(g[0].t); 
        if y and len(g)>2: add('igf',y,cat,g[1].t,g[2].t,'',g[1].l,'en','Seumas' in h)
# GDCA: anno del gioco +1 = cerimonia
r=page('en','Game Developers Choice Awards')
for g in grid(tabs(r)[0])[1:]: add('gdca',int(yr(g[0].t))+1,'Game of the Year',g[1].t,g[3].t,'',g[1].l,'en',True)
for li in r.find_all('li'):
    if li.find_parent(['table','nav','li']): continue
    h=heads(li); 
    m=re.match(r'^((?:19|20)\d\d)\s*[:–-]\s*(.+)$',one(ownli(li)))
    if not m or not h or h[0]!='List of winners' and 'Special' not in ' '.join(h): 
        continue
    cat=h[-1]; pe=bool(re.search('Pioneer|Ambassador|Lifetime|Debut|First Penguin|Community|Maverick',cat))
    t,a=split(re.sub(r'\((for .*?)\)',r'(\1)',m[2])) if not pe else (m[2],'')
    add('gdca',int(m[1])+(0 if re.search('Pioneer|Ambassador|Lifetime',cat) else 1),cat,t,a,'',None if pe else link(li),'en',False,persona=pe)
for tb in tabs(r)[1:]:
    h=heads(tb); y=yr(h[-1])
    for g in grid(tb)[1:]:
        if len(g)>=2: add('gdca',y,g[0].t+' (Online Awards)',g[1].t,g[2].t if len(g)>2 else '','',g[1].l,'en',False)
# SXSW
r=page('en','SXSW Gaming Awards')
for li in r.find_all('li'):
    h=heads(li); m=re.match(r'^(20\d\d) – (.+)$',one(ownli(li)))
    if m and h and h[0]=='Awards':
        a,_,b=m[2].rpartition(', '); add('sxsw',m[1],h[-1],a or b,b if a else '','',link(li),'en',h[-1]=='Video Game of the Year',persona=bool(PERS.search(h[-1])))
# critici E3
r=page('en','Game Critics Awards')
for li in r.find_all('li'):
    h=heads(li); m=re.match(r'^((?:19|20)\d\d): (.+)$',one(ownli(li)))
    if m and h and h[0]=='Categories': put('gca',int(m[1]),h[-1],re.sub(r'\s*\(for .*','',m[2]),main=h[-1]=='Best of Show') if False else add('gca',m[1],h[-1],re.sub(r'\s*\((for|and) .*','',m[2]),'','',link(li),'en',h[-1]=='Best of Show')
# G-Phoria
r=page('en','G-Phoria')
for li in r.find_all('li'):
    h=heads(li); m=re.match(r'^(.+?): (.+)$',one(ownli(li)))
    if m and h and h[0]=='Winners' and yr(h[-1]): put('gphoria',yr(h[-1]),m[1],m[2],main=bool(re.search(r'Game of the Year|Legend',m[1]) and 'Game of the Year' in m[1]))
# Italia
r=page('it','Italian Video Game Awards')
for li in r.find_all('li'):
    h=heads(li); 
    if not h or h[0]!='Vincitori' or li.find_parent('table'): continue
    ch=li.find_all('li'); raw=txt(li).split('\n')
    if li.find_parent('li') and len(raw)<2: continue
    if ch and any(len(txt(c).split('\n'))>1 or c.find('li') for c in ch): continue
    if len(raw)>=2:
        par=li.find_parent('li'); grp=txt(par).split('\n')[0].strip(':') if par else ''
        cat=raw[0].strip(' :'); it=bool(re.search('Italian',grp))
        for w in raw[1:2]: 
            t,a=split(w); add('italia',yr(h[1] if len(h)>1 else h[-1]),cat+(' (Premio italiano)' if it else ''),t,a,'',link(ch[0]) if ch else link(li),'it',bool(re.match(r"(Videogioco dell.Anno|Miglior Videogioco$)",cat,re.I)) ,persona=bool(re.search('Personag|Studio|Sviluppat|Carriera|Personalit',cat)))
# Repubblica ceca
r=page('en','Czech Game of the Year Awards')
for li in r.find_all('li'):
    h=heads(li); 
    if li.find_parent(['table','li']) or not h or not yr(h[0]): continue
    s=re.split(r',?\s*Nominated:',one(li))[0]; m=re.match(r'^(.+?) - (.+)$',s)
    if not m: continue
    cat,w=m[1],m[2]; pe='Hall of Fame' in cat
    q=re.match(r'^(.+?) for (.+)$',w); b=re.match(r'^(.+?) by (.+)$',w)
    t,a=(q[2],q[1]) if q and yr(h[0])<2016 else ((b[1],b[2]) if b else (w,''))
    add('ceco',yr(h[0]),cat,t,a,'',None,'en',bool(re.match(r'(Czech )?(video )?game of the year$|Best Czech Game$|Main Prize|Czech Video Game of the Year$',cat,re.I)),persona=pe)
# Germania
r=page('de','Deutscher Computerspielpreis')
for li in r.find_all('li'):
    h=heads(li)
    if li.find_parent(['table','li']) or len(h)<2 or 'Preistr' not in h[1]: continue
    m=re.match(r'^(.+?):\s+(.+)$',one(li))
    if m:
        t,a=split(m[2]); add('dcp',yr(h[1]),m[1],t,a,'',link(li),'de',bool(re.match(r'Bestes Deutsches( Spiel| und)',m[1],re.I)),persona=bool(re.search('Spieler des|Studio|Person',m[1])))
for tb in tabs(r):
    y=yr(heads(tb)[-1]); G=grid(tb)
    for g in G[1:]:
        if len(g)>2: add('dcp',y,g[0].t,g[1].t,g[-1].t,'',g[1].l,'de',g[0].t.startswith('Bestes Deutsches Spiel'),persona=bool(re.search('Spieler|Studio|Person',g[0].t)))
r=page('en','Deutscher Entwicklerpreis')
# hall of fame, hugo, grammy, korea, cedec, gamecity, Japan
def ev(p,l,title,ti,f,win=lambda g:True):
    for g in grid(tabs(page(l,title))[ti])[1:]:
        if len(g)>=2 and g[0].t and yr(g[0].t) and win(g): f(yr(g[0].t),g)
ev('vghof','en','World Video Game Hall of Fame',1,lambda y,g:add('vghof',y,'Inductee',g[1].t,g[2].t,'',g[1].l,'en',True),lambda g:g[1].bg)
ev('hugogame','en','Hugo Award for Best Game or Interactive Work',0,lambda y,g:add('hugogame',y,'Best Game or Interactive Work',g[1].t,g[2].t,g[3].t,g[1].l,'en',True),lambda g:g[1].bg)
ev('grammy','en','Grammy Award for Best Score Soundtrack for Video Games and Other Interactive Media',0,lambda y,g:add('grammy',y,'Best Score Soundtrack for Video Games',g[1].t,g[2].t,'',g[1].l,'en',True),lambda g:g[1].bg)
ev('korea','en','Korea Game Awards',0,lambda y,g:add('korea',y,"Grand Prize (President's Award)",g[1].t,g[3].t,'',g[1].l,'en',True))
ev('gamecity','en','GameCity Prize',0,lambda y,g:add('gamecity',y,'GameCity Prize',*split(g[1].t),'',g[1].l,'en',True))
G=grid(tabs(page('en','CEDEC Awards'))[0])
for g in G[1:]:
    for i in range(1,len(g)):
        if g[i] and yr(g[0].t) and G[0][i].t not in('Ref.','Ref'):
            t,a=split(g[i].t); add('cedec',yr(g[0].t),G[0][i].t,t,a,'',g[i].l,'en',False,persona=bool(re.search('Special|Author',G[0][i].t)))
r=page('en','Dragon Awards')
for tb in tabs(r):
    h=heads(tb)[-1]
    if 'Game' in h:
        for g in grid(tb)[1:]:
            if yr(g[0].t) and len(g)>2: add('dragon',yr(g[0].t),h,g[1].t,g[2].t,'',g[1].l,'en',False)
# Giappone
r=page('en','Japan Game Awards')
JP=re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')
for h3 in r.find_all('h3'):
    y=yr(txt(h3).split('(')[-1]) or yr(txt(h3))
    if not re.search(r'CESA|Japan Game Awards',txt(h3)) or not y: continue
    seen=set(); stop=False
    for e in h3.find_all_next(['li','h3','h2']):
        if e.name!='li': break
        if e.find_parent(['table']) or e.find_parent('li'): continue
        s=one(ownli(e)); s0=re.split(r'\s*\([^()]*'+JP.pattern,s)[0].strip()
        if not JP.search(s): break
        if s0 in seen and s0 in('Award for Excellence','Grand Prize'): break
        seen.add(s0)
        def w(cat,x,l):
            for k in re.split(r'(?<=\)), and (?=[A-Z])|(?<=\)) and (?=[A-Z])',x):
                k=re.sub(r'\(shared award\)','',k).strip(' ,'); m=re.match(r'^(.+?)\s*\(([^()]*(?:\([^()]*\))?[^()]*)\)$',k); add('jga',y,cat,m[1] if m else k,m[2].split(';')[0] if m else '','',l,'en',cat in('Grand Prize','Best Work'),persona=bool(re.search('Gamer|Creator|Minister',cat)))
        m=re.match(r'^(.+?)\s*\([^()]*'+JP.pattern+r'[^()]*\)\s*[–-]\s*(.+)$',s)
        if m: w(m[1],m[2],link(e) if ' and ' not in m[2] else None)
        for u in e.find_all('li'):
            q=one(ownli(u))
            if re.match('Other nominees',q) or (u.find_parent('li') is not e and 'nominees' in one(ownli(u.find_parent('li')))): continue
            m=re.match(r'^(.+?)\s*\([^()]*'+JP.pattern+r'[^()]*\)\s*(?:[–-]\s*(.+))?$',q)
            if m: 
                if m[2]: w(s0+': '+m[1],m[2],link(u))
            else: w(s0 if u.find_parent('li') is e else s0+': '+re.split(r'\s*\(',one(ownli(u.find_parent('li'))))[0],q,link(u))
# BAFTA Interactive (solo categorie di gioco e premi speciali)
r=page('en','BAFTA Interactive Entertainment Awards')
CNT={}
for e in r.find_all(['li','p','dt','dd']):
    h=heads(e); 
    if not h or not re.match(r'Game|Audio|Sound|Best UK|Innovative|Music|Moving|Children|Computer Prog|Interactivity|Design|Technical|Special',h[0]) or e.find_parent(['table','li']): continue
    CNT.setdefault(h[0],[]).append(e.name+': '+one(ownli(e))[:150]+(' ||'+' | '.join(one(x)[:60]+('*' if x.find('b') else '') for x in e.find_all('li')[:3]) if e.find('li') else ''))
if __name__=='__main__' and '-b' in sys.argv:
    for k,v in CNT.items(): print(k,v[:4])
# lista GOTY
r=page('en','List of Game of the Year awards')
NEW={'Electronic Gaming Awards (formerly Arcade Awards)':'arcade','Famitsu Awards':'famitsu','VSDA Awards':'vsda','Japan Game Awards (formerly CESA Awards)':'jga_','Golden Joystick Awards':'joystick_','Spike Video Game Awards':'vga_','The Game Awards':'tga_','D.I.C.E. Awards':'dice_','British Academy Games Awards (BAFTA Games Awards)':'bafta_','Game Developers Choice Awards':'gdca_','New York Game Awards':'nyga_','SXSW Gaming Awards':'sxsw_','Czech Game of the Year Awards':'ceco_'}
PM={'Ars Technica':'arst','Destructoid':'destructoid','Easy Allies':'easyallies','Edge':'edge','Electronic Gaming Monthly (EGM)':'egm','Empire':'empire','Entertainment Weekly':'ew','Eurogamer':'eurogamer','Game Informer':'gameinformer','GameSpot':'gamespot','GameSpy':'gamespy','GamesRadar+':'gamesradar','Gamest':'gamest','GameTrailers':'gametrailers','Giant Bomb':'giantbomb','The Guardian':'guardian','Hardcore Gamer':'hardcoregamer','IGN':'ign','Kotaku':'kotaku','PC Gamer':'pcgamer','Polygon':'polygon','The Telegraph':'telegraph','Time':'time','USgamer':'usgamer','Yahoo!':'yahoo'}
CROSS=[]
for tb in tabs(r):
    h=heads(tb)[-1]; k=NEW.get(h) or PM.get(h); G=grid(tb)
    if not k: print('??',h); continue
    if k=='arcade':
        for g in G[1:]:
            for i in range(1,len(g)):
                if g[i] and yr(g[0].t): add(k,yr(g[0].t),G[0][i].t+' Game of the Year',g[i].t,'','',g[i].l,'en',True)
        continue
    for g in G[1:]:
        if len(g)<2 or not yr(g[0].t): continue
        if k.endswith('_'): CROSS.append((k[:-1],yr(g[0].t),g[1].t)); continue
        add(k,yr(g[0].t),'Game of the Year',g[1].t,g[3].t if len(g)>3 else '','',g[1].l,'en',True)
if __name__=='__main__':
    from collections import Counter
    seen=set(); O=[]
    for x in lib.R:
        k=(x['p'],x['y'],x['c'],x['t'])
        if k in seen: continue
        seen.add(k); O.append(x)
    json.dump(O,open(CART+'r_vg.json','w'),ensure_ascii=False); json.dump(CROSS,open(CART+'cross_vg.json','w'))
    print(len(O)); c=Counter(x['p'] for x in O)
    for p in c:
        ys=sorted({x['y'] for x in O if x['p']==p}); mm=Counter(x['y'] for x in O if x['p']==p and x['m'])
        print(p,c[p],ys[0],ys[-1],'mancano',[y for y in range(ys[0],ys[-1]) if y not in ys],'main assenti',[y for y in ys if y not in mm],'multi',{y:n for y,n in mm.items() if n>1})
