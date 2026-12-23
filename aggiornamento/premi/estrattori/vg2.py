import sys,json,re
from lib import *
import lib
from collections import Counter,defaultdict
sys.argv=['x']
src=open(QUI+'vg.py').read().split("def ceremony")[0]; exec(src)   # split, ownli, PERS, JUNK
O=json.load(open(CART+'r_vg.json')); CROSS=json.load(open(CART+'cross_vg.json'))
lib.R[:]=[]
def lis(l,t):
    r=page(l,t)
    for li in r.find_all('li'):
        if li.find_parent(['table','li']): continue
        h=heads(li)
        if h: yield h,li,one(ownli(li))
# XYZZY
for h,li,s in lis('en','XYZZY Awards'):
    m=re.match(r'^((?:19|20)\d\d): (.+)$',s)
    if not m or h[0]!='Awards' or len(h)<2: continue
    for w in re.sub(r'\s*\((tie|[^()]*tie[^()]*)\)','',m[2]).split('; '):
        w=re.sub(r'^and ','',w); q=re.match(r'^(.+?),? by (.+)$',w); add('xyzzy',m[1],h[-1],q[1] if q else w,q[2] if q else '','',None,'en',h[-1]=='Best game')
for h,li,s in lis('en','Interactive Fiction Competition'):
    m=re.match(r'^((?:19|20)\d\d): (?:Tie: )?(.+)$',s)
    if m and h[0]=='Winners':
        for w in (re.split(r' and (?=Uncle Zeb)',m[2])): q=re.match(r'^(.+?),? by (.+)$',w); add('ifcomp',m[1],'First place',q[1] if q else w,q[2] if q else '','',None,'en',True)
for g in grid(tabs(page('en','Nebula Award for Best Game Writing'))[0])[1:]:
    if len(g)>3 and g[1] and g[1].bg and yr(g[0].t): add('nebulagame',int(yr(g[0].t))+1,'Best Game Writing',g[2].t,g[1].t,g[3].t,g[2].l,'en',True)
for g in grid(tabs(page('en','Annie Award for Best Animated Video Game'))[1])[1:]:
    if len(g)>2 and g[1] and '‡' in g[1].t and yr(g[0].t): add('annie',int(yr(g[0].t))+1,'Best Animated Video Game',re.sub('‡','',g[1].t),g[2].t,'',g[1].l,'en',True)
# Entwicklerpreis
r=page('de','Deutscher Entwicklerpreis')
DJ=re.compile(r'PR-|Marketing|Publisher|Portal|Zeitschrift|Magazin|Website|Händler|Platz|Distribut|Community',re.I)
def dep(y,c,w,l=None):
    c=re.sub(r'\s*(des Deutschen Entwicklerpreises)?\s*20\d\d','',c).strip(' –')
    if DJ.search(c): return
    w=re.sub(r'\s*\([\d,.]+ ?%\)','',w); t,a=split(w); add('dep',y,c,t,a,'',l,'de',bool(re.match(r'Bestes Deutsches Spiel$',c,re.I)),persona=bool(re.search(r'Studio|Hall of Fame|Newcomer|Förder|Sonderpreis|Ehren',c)))
for h,li,s in lis('de','Deutscher Entwicklerpreis'):
    m=re.match(r'^(.+?):\s+(.+)$',s)
    if m and h[0]=='Preisträger' and len(h)>1 and yr(h[1]): dep(yr(h[1]),m[1],m[2],link(li))
for tb in tabs(r):
    h=heads(tb)
    for g in grid(tb)[1:]:
        if len(g)>1 and g[1]: dep(yr(h[1]),g[0].t,g[1].t,g[1].l)
# BAFTA Interactive
r=page('en','BAFTA Interactive Entertainment Awards')
for e in r.find_all('dd'):
    h=heads(e)
    if not h or not re.match(r"Game|Audio|Innovative|Music|Moving|Children's Ent|Computer Prog|Interactivity|Design",h[0]): continue
    m=re.match(r'^((?:19|20)\d\d): ?(.+)$',one(e))
    if m and not m[2].startswith('('): add('baftai',m[1],h[0].split(' (')[0],re.sub(r'\s*\((for |website|Multi).*?\)','',re.sub(' by Purple.*','',m[2])),'','',link(e),'en',h[0] in('Games','Games – Console','Games – PC','Games – Mobile Device'))
# Canada 2023
for t in tabs(page('en','Canadian Game Awards')):
    if '2023' in heads(t)[-1] and heads(t)[0]=='Winners':
        for g in grid(t)[1:]:
            if len(g)<3 or JUNK.search(g[1].t): continue
            l=g[2].e.find('li'); e=ownli(l) if l else g[2].e; a,b=split(one(e))
            add('canadian',2023,g[1].t+(' (Indie Awards)' if 'Indie' in ' '.join(heads(t)) else ''),a,b,'',link(e),'en',g[1].t=='Game of the Year',persona=bool(PERS.search(g[1].t)))
for y,c,t,a,l in ((2009,'Bestes Deutsches Spiel','Das Schwarze Auge: Drakensang','Radon Labs','Das Schwarze Auge: Drakensang'),(2009,'Bestes Jugendspiel','Das Schwarze Auge: Drakensang','Radon Labs','Das Schwarze Auge: Drakensang'),(2009,'Bestes internationales Spiel','Wii Fit','Nintendo','Wii Fit'),(2009,'Bestes internationales Spiel','LittleBigPlanet','Media Molecule','LittleBigPlanet'),(2010,'Bestes Deutsches Spiel','Anno 1404','Related Designs','Anno 1404')):
    add('dcp',y,c,t,a,'',l,'de',c=='Bestes Deutsches Spiel')
O=[x for x in O if not(x['p']=='canadian' and x['y']==2023) and not(x['p']=='dcp' and x['y']==2010 and 'internationales' in x['c'])]
add('dcp',2010,'Bestes internationales Spiel','Anno 1404','Related Designs','','Anno 1404','de')
N=[]
CX=defaultdict(list)
for p,y,t in CROSS: CX[p].append((y,t))
nn=lambda s:re.sub(r'\W','',s.lower())
for x in O+lib.R:
    p,y,c=x['p'],x['y'],x['c']
    c=re.sub(r',? ?\((presented|sponsored) by.*?\)\s*$','',c,flags=re.I); c=re.sub(r',? sponsored by.*$','',c,flags=re.I).strip(' ,')
    c=re.sub(r'^The [\'"“‘](.+?)[\'"”’] Award$',r'\1',c); c=re.sub(r'\s*- Nagrodna Główna','',c)
    x['c']=c
    if x['l'] and re.search(r'Awards?$|Awards \d|Choice Awards|Annual',x['l']): x['l']=None
    if x['z'] and re.search('First-Person|Third-Person',c): x['z']=0
    if p=='bafta' and y in(2004,2006) and re.match(r'Game on Any Platform|Game$',c): x['m']=1
    if p=='bafta' and c=='Best Game': x['m']=1
    if p=='joystick' and re.search('^(Computer|Console) Game of the Year',c) and y in(1988,1990,1993): x['m']=1
    if p=='italia' and y>=2018 and re.match(r'(Gioco dell.Anno|Best Italian Games?)$',c): x['m']=1
    if p=='ceco' and any(a==y and nn(b)[:8]==nn(x['t'])[:8] for a,b in CX['ceco']) and y in(2010,2018) and re.search('in Czech|Award',c): x['m']=1
    if p=='ceco': x['t']=re.sub('^Main Award: ','',x['t'])
    if p=='ceco' and re.match('Main Award',x['t']): x['m']=1
    if p=='steam' and c.startswith('Hall of Fame'): x['z']=0
    if p=='gdca' and c=='Innovation Award' and ';' in x['t']:
        for t in x['t'].split('; '): N.append(dict(x,t=t.strip(),l=None))
        continue
    if p in('gdca',) and x['z']:
        m=re.match(r'^(.+?)\s*(?:\((.+)\)|, ((?:co-?)?(?:founder|creator|lead|creative|early|Emmy|developer).*))$',x['t'])
        if m: x['t'],x['n']=m[1],(m[2] or m[3])
    N.append(x)
seen=set();F=[]
for x in N:
    k=(x['p'],x['y'],x['c'].lower(),nn(x['t']))
    if k in seen: continue
    seen.add(k);F.append(x)
have={(x['p'],x['y']) for x in F}
print('non coperti da GOTY list:',[(p,y,t) for p,y,t in CROSS if p in('ceco','joystick','bafta') and (p,y) not in have and (p,y+1) not in have])
for p,y,t in CROSS:
    if (p=='ceco' and y in(2020,2021)) or (p=='joystick' and y in (1994,)): 
        for q in [t]: 
            m=re.match(r'^(Consoles|Handhelds): (.+)$',q); F.append(dict(p=p,y=y,c=(m[1][:-1]+' Game of the Year') if m else 'Game of the Year',t=m[2] if m else q,au='',ed='',l=None,m=1,n='',z=0))
json.dump(F,open(CART+'r_vg2.json','w'),ensure_ascii=False); print(len(F)); c=Counter(x['p'] for x in F); print({p:c[p] for p in('xyzzy','ifcomp','nebulagame','annie','dep','baftai','canadian','ceco')})
print([ (x['y'],x['c'],x['t'],x['au']) for x in F if x['p']=='dep' and x['m']]); print([(x['y'],x['t']) for x in F if x['p'] in('annie','nebulagame')])
