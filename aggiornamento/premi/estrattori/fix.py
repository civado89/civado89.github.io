# pulizia e unione dei tre ambiti -> tutto.json
from lib import *
import lib
from collections import Counter,defaultdict
J=lambda f: json.load(open(CART+f))
B,V=J('r_bg.json'),J('r_vg2.json'); F=J('r_fu1.json')+J('r_fu2.json')+J('r_fu3.json')
def mk(p,y,c,t,au='',ed='',l=None,m=0,n='',z=0): return dict(p=p,y=y,c=c,t=t,au=au,ed=ed,l=l,m=m,n=n,z=z)
# ============ boardgame
B+= [mk('sdj',2014,'Kennerspiel des Jahres','Istanbul','Rüdiger Dorn','Pegasus Spiele','de:Istanbul (Spiel)',1),
 mk('asdor',2003,'As d’Or','Alhambra','Dirk Henn','Queen Games','de:Der Palast von Alhambra',1),
 mk('asdor',2004,'As d’Or','Les Aventuriers du Rail (Zug um Zug)','Alan R. Moon','Days of Wonder','de:Zug um Zug',1),
 mk('jda',2025,'Juego del Año','Caza Bombas (Bomb Busters)','Hisashi Hayashi','Devir','de:Bomb Busters',1),
 mk('dicetower',2022,'Game of the Year','Heat: Pedal to the Metal','Asger Harding Granerud, Daniel Skjold Pedersen','Days of Wonder','de:Heat (Spiel)',1)]
seen=set()
for r in list(B):
    k=(r['p'],r['y'],r['c'],r['t'])
    if k in seen: B.remove(r)
    seen.add(k)
for y,t,a,e in ((2018,'Chronicles of Crime','David Cicurel','Lucky Duck Games'),(2019,'Wingspan','Elizabeth Hargrave','Stonemaier Games'),(2020,'Tekhenu: Obelisk of the Sun','Daniele Tascini','Board&Dice'),(2021,'Cascadia','Randy Flynn','Flatout Games'),(2022,"Wonderland's War",'Tim Eisner','Druid City Games'),(2023,'Earth','Maxime Tardif','Inside Up Games'),(2024,'Arcs','Cole Wehrle','Leder Games'),(2025,'Galactic Cruise','T.K. King','Kinson Key Games')):
    B.append(mk('bgoty',y,'Board Game of the Year',t,a,e,None,1))
r_=page('es','Salón de la Fama de BoardGameGeek'); y=None
EN={'Civilización':'Civilization','Los colonos de Catán':'Catan','Tigris y Éufrates':'Tigris & Euphrates','Aventureros al tren':'Ticket to Ride','Agrícola':'Agricola','Los castillos de Borgoña':'The Castles of Burgundy'}
for h in r_.find_all(['h2','h3']):
    s=txt(h); m=re.search(r'en (20\d\d)$',s)
    if h.name=='h2': y=int(m[1]) if m else None
    elif y:
        k=re.match(r'^(.+) \((\d{4})\)$',s); B.append(mk('bgghof',y,'Hall of Fame',EN.get(k[1],k[1]),'','',None,1,'gioco del '+k[2]))
# ENNIE dal 2018: la cella è "Titolo, editore Authors: …"
B=[r for r in B if not(r['p']=='ennie' and r['y']>=2018)]
for y in range(2018,ANNO+1):
    g=grid(tabs(page('en',f"{y} {'ENNIE' if y>2021 else 'ENnie'} Award winners"))[0])
    for row in g[1:]:
        if len(row)<2 or not row[1] or row[0].t=='Category': continue
        c=row[0].t.replace('Non – Digital','Non-Digital'); raw=re.sub(r'[\xa0 ]+',' ',row[1].raw).strip()
        pz=re.split(r'\n(?!\s*(?:Authors?|Artists?|Art|Cartographers?|Editing|Layout|Writ)\b)',raw) if '(Tie)' in raw else [raw.replace('\n',' ')]
        for x in pz:
            x=x.strip()
            if not x or x=='(Tie)': continue
            q=re.split(r'[;,]?\s*\b(?:Authors?|Artists?|Cartographers?|Editing(?:/Sensitivity)?|Art|Layout/Design|Writers?|Designers?)\s*:\s*',x)
            testa=q[0].strip(' ;,'); au=re.sub(r'\s+(and|&)\s+',', ',q[1]).strip(' ,;.') if len(q)>1 else ''
            if testa.startswith('Eat the Reich'): t,ed='Eat the Reich','Rowan, Rook and Decard'
            elif testa.startswith('Lost Tales of Myth'): t,ed,au='Lost Tales of Myth Drannor','D&D Adventurers League','Alan Patrick, Greg Marks, Robert Adducci'
            elif testa.startswith('Mörk Borg Artpunk') and 'Pelle' in testa: t,ed,au='Mörk Borg Artpunk RPG','Free League Publishing','Pelle Nilsson, Johan Nohr'
            elif testa.startswith('Shadowdark'): t,ed='Shadowdark RPG','The Arcane Library'
            elif testa.startswith('City of Mist'): t,ed='City of Mist','Son of Oak Game Studio'
            elif testa.startswith('Fabula Ultima'): t,ed='Fabula Ultima – Core Rulebook','Need Games, Rooster Games'
            elif testa.startswith('Dragonbane Core'): t,ed,au='Dragonbane Core Set','Free League Publishing','Francesca Baerald, Niklas Brandt'
            elif testa.startswith('Alice is Missing'): t,ed='Alice is Missing','Hunters Entertainment, Renegade Game Studios'
            elif 'Rowan' in testa: t,ed=testa.split(', Rowan')[0],'Rowan, Rook and Decard'
            else:
                z=re.sub(r',\s*(Inc|Ltd|LLC|Co)\b',r' \1',testa); m=re.match(r'^(.+), ([^,]+)$',z); t,ed=(m[1],m[2]) if m else (z,'')
            a=[k for k in au.split(', ') if k]
            if len(a)>6: au=', '.join(a[:5])+' e altri'
            B.append(mk('ennie',y,c,t,au,ed,row[1].l and 'en:'+row[1].l if row[1].l and ':' not in str(row[1].l)[:3] else row[1].l))
for r in B:
    pass
for r in B:
    if r['p']=='games100' and r['c'].startswith('Game of the Year'): r['m']=1
    if r['p']=='ennie': r['m']=int(bool(re.search(r'^Product Of The Year$|^Best Game$',r['c'],re.I)))
    if r['p']=='ennie' and re.search('Publisher|Company|Podcast|Blog|Website',r['c']): r['z']=1
    if r['p']=='sdj' and 'Kinder' not in r['c'] and r['c'].endswith('des Jahres'): r['m']=1
    r['ed']=re.sub(r'^—N/a$','',r['ed'])
# ============ videogiochi: categorie da tavolo spostate di ambito
for r in V:
    r['a']='b' if (r['p']=='sxsw' and 'Tabletop' in r['c']) or (r['p']=='dragon' and re.search('Board|Tabletop|Miniatures',r['c'])) else 'v'
    if r['p']=='dep' and re.search(r'^Die Siedler$',r['t']): r['t']='Die Siedler – Aufstieg eines Königreichs'
for r in B: r['a']='v' if r['p']=='games100v' else 'b'
# ============ fumetti
X=[]; 
# Imaginaire e Seiun rifatti
D={}
for T in tabs(page('fr',"Grand prix de l'Imaginaire de la meilleure bande dessinée")):
    for g in grid(T)[1:]:
        if len(g)>3 and g[1] and g[1].bg=='#cddeff' and g[1].t: D.setdefault((yr(g[0].t),g[2].t,g[3].t,g[2].l),[]).append(g[1].t.strip(' *'))
for (y,t,e,l),a in D.items(): X.append(mk('imaginaire',y,'Meilleure bande dessinée / manga',t,', '.join(dict.fromkeys(a)),e,'fr:'+l if l else None,1))
F=[r for r in F if r['p'] not in('seiun','imaginaire')]
for T in tabs(page('en','Seiun Award')):
    if heads(T)[-1]=='Best Comic':
        g=grid(T)[1:]; n=Counter(r[0].t for r in g)
        for r in g:
            if n[r[0].t]<=2 or r[1].bg: X.append(mk('seiun',yr(r[0].t),'Best Comic',re.sub(r'\s*\((?=[^()]*[\u3040-\u9fff])[^()]*(\([^()]*\)[^()]*)?\)','',r[1].t),r[2].t,'','en:'+r[1].l if r[1].l else None,1))
# Jabuti
for y,c,t,a,e in ((2017,'1º lugar','Castanha do Pará','Gidalti Oliveira Moura Júnior','indipendente'),(2017,'2º lugar','Hinário Nacional','Marcello Quintanilha','Veneta'),(2017,'3º lugar','Quadrinhos dos Anos 10','André Dahmer','Companhia das Letras'),(2018,'','Angola Janga',"Marcelo D'Salete",'Veneta'),(2019,'','Jeremias: Pele','Rafael Calça e Jefferson Costa','Panini / Mauricio de Sousa Produções'),(2020,'','Silvestre','Wagner Willian','Darkside'),(2021,'','META: Depto. de Crimes Metalinguísticos','André Freitas, Omar Viñole, Marcelo Saravá e Dayvison Manes','Zarabatana Books'),(2022,'','Escuta, Formosa Márcia','Marcello Quintanilha','Veneta'),(2023,'','Mukanda Tiodora',"Marcelo D'Salete",'Veneta'),(2024,'','Como Pedra','Luckas Iohanathan','Comix Zone!'),(2025,'','Mais uma História para o Velho Smith','Orlandeli','Gambatte')):
    X.append(mk('jabuti',y,'Histórias em Quadrinhos'+(' – '+c if c else ''),t,a,e,None,int(not c or c[0]=='1')))
# Bronzen Adhemar
for T in tabs(page('nl','Bronzen Adhemar')):
    if 'laureaten' in heads(T)[-1]:
        for r in grid(T)[1:]:
            m=re.match(r'^([^(]+?)(?:, tekenaar[^(]*)?\s*(?:\((.*)\))?$',r[1].t); X.append(mk('adhemar',yr(r[0].t),'Bronzen Adhemar',(m[1] if m else r[1].t).strip(' ,'),'','',None,1,m[2] or '' if m else '',1))
F+=X
def comma_ed(r):
    """'Autori, Editore' -> autori / editore"""
    if not r['ed'] and ', ' in r['au']: r['au'],r['ed']=r['au'].rsplit(', ',1)
EDW=re.compile(r'(Verlag|verlag|Comics|Carlsen|Egmont|Ehapa|Reprodukt|avant|Edition|Cross Cult|Splitter|Tokyopop|Panini|Schreiber|Lappan|Rowohlt|Salleck|Dino|Zwerchfell|Jaja|Knesebeck|Ullstein|Suhrkamp|Eichborn|Ueberreuter|comicplus|Luftschacht|Feest|Kunst|Alibri|Zweitausendeins|KiWi|Heyne|Rotopol)')
out=[]
for r in F:
    p,c,t=r['p'],r['c'],r['t']; r['a']='f'
    r['au']=re.sub(r'\*+|\(tie\)','',r['au']).strip(' ,'); r['t']=t=re.sub(r'\*+$','',t).strip()
    if re.fullmatch(r'n\.?a\.?|–|not awarded',t,re.I) or 'Prijs niet uitgereikt' in t: continue
    if p=='eisner':
        c=c.replace('—','–').replace(' (tie)',''); c=re.sub(r'Album[-: ]+ ?(?=New|Reprint)','Album–',c); r['c']=c
        r['m']=int(c in('Best Graphic Album','Best Graphic Album–New','Best Continuing Series'))
    if p=='harvey':
        r['m']=int(c in('Book of the Year','Best Continuing or Limited Series','Best Graphic Album of Original Work','Best Graphic Album'))
        r['c']=c=c.replace('Best Biographical, Historical, or Journalistic Pre','Best Biographical, Historical, or Journalistic Pre')
        if t.isupper() and len(t)>4: r['t']=re.sub(r"\b(Of|The|And|A|In|To|For|My|On|With|By|At)\b",lambda m:m[0].lower(),t.title().replace("’S","’s").replace("'S","'s")); r['t']=r['t'][0].upper()+r['t'][1:]
        r['t']=re.sub(r'^Lifetime Achievement:\s*','',r['t']); r['au']=re.sub(r'[;,]?\s*translated by .*$','',r['au'])
        if re.match('Lifetime|.*Hall of Fame|.*Pioneer',c): r['z']=1
    if p in('wizard','lulu','kirby') and r['z'] and r['ed']: r['n']='per '+r['ed']; r['ed']=''
    if p=='lucca':
        m=re.match(r'^(.+?) per (.+)$',r['t'])
        if m and re.search('graphic novel|serie|breve|fumetto dell|opera|seriale',c,re.I): r['t'],r['au']=m[2],m[1]; r['z']=0
        k=re.match(r'^(.+), ([^,]*(?:Press|Edizion|Editor|Publishing|Panini|Bao|Oblomov|Rizzoli|Comics|Mondadori|Feltrinelli)[^,]*)$',r['t'])
        if k and not r['ed'] and not r['z']: r['t'],r['ed']=k[1],k[2]
        r['m']=int(bool(re.search(r'graphic novel|Fumetto dell.anno|Yellow Kid per l.autore (ital|stran)|Yellow Kid per il disegnatore|Miglior serie$|seriale',c,re.I)))
    if p=='japanexpo':
        if r['z'] and not re.search('author|artist|screenplay|career|guest|personal',c,re.I):
            r['z']=0; m=re.match(r'^(.+?), (?=[A-ZÀ-Ž])(.+)$',t)
            if m and not re.search('Movie',c): r['t'],r['au']=m[1],m[2]
        m=re.match(r'^(.+) for (.+)$',r['t'])
        if m and 'creenplay' in c: r['t'],r['n'],r['z']=m[1],'per '+m[2],1
    if p=='dirks' and re.search('Szenario|Zeichn|Artwork',c): r.update(n='per '+r['au']+(' ('+r['ed']+')' if r['ed'] else ''),au='',ed='',z=1)
    if p in('sondermann','maxmoritz'):
        if not r['z']: comma_ed(r)
        m=re.match(r'^(Import|Eigenproduktion|für Kinder und Jugendliche|Kinder|Reprint|Klassiker)[^:]{0,30}: (.+)$',r['t'])
        if m: r['t']=m[2]; r['c']=c+' – '+m[1]
        if p=='maxmoritz': r['m']=int(bool(re.match(r'Best(er|e) deutschsprachiger? Comic(-Künstler(in)?)?$|Best(er|e) deutschsprachige[r]? Comic-Künstler(in)?$',c)))
        if p=='sondermann': r['m']=int(c in('Comic international','Comic national','Comic (international)','Comic (national)') or c.startswith('Sondermann-Preis') or c=='Sondermann')
    if p=='maxmoritz' and r['z'] and re.search('Publikation|Debüt',c): r['z']=0
    if p=='icom':
        r['m']=int(bool(re.match(r'Bester? Fanzine|Bestes Fanzine|Bester (Independent|Lang|langer)[- ]Comic$|Bester Independent Comic',c)) and 'Sonderpreis' not in c)
        if r['z'] and not re.search('Artwork|Szenario|Zeichner|Autor|Leistung',c): r['z']=0
    if p=='ginco': r['m']=int(bool(re.search(r'Lang-Comic|langer Comic|Bester Comic|Langformat',c)))
    if p=='peng': r['m']=int(c in('Bester Comic','Bester deutschsprachiger Comic'))
    if p=='artemisia': r['m']=int(bool(re.search(r'^(Prix Artémisia|Grand [Pp]rix( Art[ée]misia)?)$',c)))
    if p=='micheluzzi':
        r['c']=c=c.replace('dal, Disegno','dal disegno').replace('di, un','di un').replace(', di un',' di un').replace(', Estero',' estero').replace('non Realistico','non realistico').replace('Realistico','realistico')
        s=re.sub(r'; trad\. .*$','',r['t'])
        if not r['z']:
            k=[x for x in re.split(r' [-–] ',s) if x]
            if len(k)>=2 and not r['au']: 
                r['t'],r['au']=k[0],k[1]
                if len(k)>2: r['ed']=k[-1]
            elif not r['au'] and re.match(r'^(.+?), (?=[A-ZÀ-Ž][a-zà-ž]+ [A-Z])(.+)$',s) and r['y']>=2018: m=re.match(r'^(.+?), (?=[A-ZÀ-Ž][a-zà-ž]+ [A-Z])(.+)$',s); r['t'],r['au']=m[1],m[2]
            else: r['t']=s
        if not r['au'] and r['ed'] and re.search(r' [-–] ',r['ed']) and not r['z']: k=re.split(r'\s+[-–]\s*,?\s*',r['ed']); r['au'],r['ed']=k[0],k[-1] if len(k)>1 else ''
        r['ed']=r['ed'].strip(' -–,'); r['au']=r['au'].strip(' -–,')
        r['m']=int(bool(re.fullmatch(r'Miglior(e)? ([Ff]umetto|opera a fumetti|libro a fumetti|romanzo grafico|serie italiana|serie o miniserie italiana|storia|[Gg]raphic [Nn]ovel)',c)))
    if p=='saintmichel':
        if re.match(r't\. ?\d|tome',r['ed']): r['t']+=', '+r['ed']; r['ed']=''
        if r['ed'] and not re.search('Dargaud|Casterman|Dupuis|Lombard|Glénat|Delcourt|Futuro|Humano|Dupuis|Albin|Grasset|Fayard',r['ed']): r['n']=r['ed']; r['ed']=''
    if p=='intmanga':
        m=re.match(r'^(.+) \(([A-Z][A-Za-z .]+)\)$',r['t'])
        if m: r['t'],r['n']=m[1],m[2]
        r['z']=0
    if p=='landerneau' or p=='libraires':
        m=re.match(r'^(.+?)\.?, (Dupuis|Le Lombard)$',r['t'])
        if m: r['t'],r['ed']=m[1],m[2]
        r['t']=re.sub(r', (Marcinelle|coll\.).*$','',r['t']); r['ed']=re.sub(r'^(coll|d.après).*$','',r['ed'])
    if p in('atomium','topffer','jca') and re.search(r'^(.+?),? (pour|for|avec) (.+)$',r['t']+(' '+r['au'] if r['z'] else '')) and r['z']:
        m=re.search(r'^(.+?),? (pour la série|pour|for|avec) (.+)$',r['t'])
        if m:
            if re.search('ensemble|carrière|achievement|contribut',m[3]): r['t'],r['n']=m[1],'per '+m[3]
            else: r['t'],r['au'],r['z']=m[3],m[1],0
    if p=='topffer':
        m=re.match(r'^(.+) pour (.+)$',r['au'])
        if m: r['t'],r['au']=m[2],m[1]
    if p=='shogakukan' or p=='kodansha': r['z']=0
    if p=='bungeishunju' and not r['au']:
        m=re.match(r'^(.+?) for (.+)$',t); r['z']=1
        if m: r['t'],r['n']=m[1],'per '+m[2]
    if p=='angouleme':
        k=re.match(r'^(.+?), (Actes Sud - l.An 2)$',r['t'])
        if k: r['t'],r['ed']=k[1],k[2]
        if 'chrétienne' in c and r['au'] and re.search(r'^[A-ZÉ][\w\-]+ [A-ZÉ]',r['t']) and not re.search(r'^[A-ZÉ][\w\-]+ [A-ZÉ]',r['au']): r['t'],r['au']=r['au'],r['t']
        if 'Goscinny' in c and r['y']==2026: continue
    if p=='mcduffie':
        m=re.match(r'^(.+) \(([^()]+)\)$',r['t'])
        if m: r['t'],r['ed']=m[1],m[2]
    if p=='alley': r['t']=re.sub(r' - [\d.]+ points?$','',r['t'])
    if p=='haxtur':
        m=re.match(r'^(.+?),? de (?=[A-Z])(.+)$',r['t'])
        if m and 'Portada' in c and not r['au']: r['t'],r['au']=m[1],m[2]
        r['t']=re.sub(r' y$|\s*,$','',r['t'])
    if p=='trillo':
        m=re.match(r'^(.+) por (.+)$',r['t'])
        if m and r['z']: r['t'],r['n']=m[1],'per '+m[2]
        r['ed']=r['ed'].split(')')[0]; r['c']=c[:90]
    if p=='glyph' and r['z'] and '; ' in r['t']: r['t']=r['t'].split(';')[0]
    if p=='glyph' and not r['z'] and re.match(r'^(Marvel|DC|Fantagraphics|Image|Dark Horse|IDW|Lion Forge)[^,]*$',r['au']): r['ed'],r['au']=r['au'],''
    if p=='ncauk':
        r['t']=re.sub(r'^\(Comics International[^)]*\): ','',r['t'])
        if r['z'] and re.search('Story|Comic|Trade|Collected|Publication|Strip',c): r['z']=0; r['au']=re.sub(r'^per by ','',r['n']); r['n']=''
    if p=='dougwright':
        r['c']=c=re.sub(r'^The Doug Wright Award for (?=[bB]est)','',c); r['c']=c[0].upper()+c[1:]; r['n']=r['n'].strip(' *')
    if p=='shuster':
        r['c']=re.sub(r'\s*\(\d{4}[–-]?.*$','',c)
        if re.match(r'^.{3,40} for (.+)$',r['t']) and r['z']: m=re.match(r'^(.+?) for (.+)$',r['t']); r['t'],r['n']=m[1],'per '+m[2]
    if p=='shazam' and r['z']: m=re.match(r'^(.+?)(?:, | )(["“].+|[A-Z][^,]*)$',r['t']) if '"' in r['t'] else re.match(r'^([^,]+), (.+)$',r['t']); 
    if p=='shazam' and r['z'] and m: r['t'],r['n']=m[1],('per '+m[2]) if '"' not in m[2] else m[2].strip('"')
    if p=='pulitzer' and r['z']: 
        q=r['n'].split('. ',1); r['ed']=''; r['n']=q[0][4:]+(': '+q[1] if len(q)>1 else '')
    if p=='icom':
        m=re.match(r'^(.+) von (.+?) \(((?:Selbst|Verlags)\w*)$',r['c'])
        if m: r['ed']=r['t'].rstrip(')'); r['c'],r['t'],r['au']='Lobende Erwähnungen',m[1],m[2]
        elif re.match(r'Carrier of|Sinnerman',r['c']): r['t']=r['c']+': '+r['t']; r['c']='Lobende Erwähnungen'
        r['ed']=re.sub(r'^(Verlags|Selbst)ver\w+: |, ISBN.*$','',r['ed'])
    if p=='stripschap':
        m=re.match(r'^([^(]+?)\s*\((.+)\)$',r['t'])
        if m: r['t'],r['n']=m[1],'per '+m[2]
        r['t']=r['t'].split(', pseudoniem')[0]
    if p=='ringo' and r['ed'] and re.search(r'\.com|/',r['ed']) and not re.search('[A-Z]',r['ed'][:1]): r['n']=r['ed']; r['ed']=''
    if p in('mangataisho','konomanga','nextmanga','tezuka','seiun') and not r['au'] and r['z'] and p!='tezuka': r['z']=0
    out.append(r)
F=out+[mk('angouleme',2026,'Prix René-Goscinny','Soli Deo Gloria','Jean-Christophe Deveney','Dupuis'),mk('angouleme',2026,'Prix René-Goscinny – jeune scénariste','Les Cheveux d’Édith','Fabienne Blanchut, Catherine Locandro','Dargaud')]
for r in F: r['a']='f'
for y,c,t in ((2025,'Gra Roku dla Dzieci','Toriki'),(2025,'Gra Roku dla Całej Rodziny','Mycelia'),(2025,'Gra Roku Średniozaawansowana','Piraci z Maracaibo'),(2025,'Gra Roku Ekspercka','Voidfall'),(2025,'Gra Roku Przygodowa','Fateforge: Kroniki Kaan'),(2025,'Gra Roku dla Dwóch Osób','Władca Pierścieni: Pojedynek o Śródziemie')): B.append(dict(mk('gra',y,c,t),a='b'))
A=B+V+F
MR={'gra':r'dla Całej Rodziny','kirby':r'Best Continuing Series|Best Graphic Album','dragon':r'Best .*PC/Console|Best Digital Game|Board Game|Tabletop','wizard':r'^Favorite (Ongoing|Regular|Continuing)','lulu':r'^Lulu of the Year','quaidesbulles':r'Ouest-France','atomium':r'^(Prix )?Atomium de Bruxelles','ignatz':r'^Outstanding Graphic Novel','dougwright':r'(?i)best book$','peng':r'^Bester (deutscher |deutschsprachiger )?Comic$','ginco':r'Bester (Lang|Einzelband|Graphic Novel)','eagle':r'(?i)^(Award for )?(Favourite|Best) ((American|UK|British) )?((Colou?r|Black & White) )?(Comic ?book|Comic Book|Comic|Title)( \((US|UK|Dramatic|American|British)\)| - (American|British)|, (American|British))?$','games100v':r'^Game of the Year','jbp':r'^meilleur jeu$|meilleur jeu étranger pour joueurs','ncauk':r'^Best Comic( \((British|International)\)| Now| in the World Today)$|^Best Comic ','japanexpo':r'Grand Pri','jca':r'^Grand Prize|^Minister','glyph':r'^Story of the Year','bos':r'(?i)^miglior gioco|^Best of Show'}
for r in A:
    if r['p'] in MR and not (r['p'] in('jca','japanexpo','glyph') and r['m']): r['m']=int(bool(re.search(MR[r['p']],r['c']))) if r['p']!='gra' or r['y']>=2022 else r['m']
    if r['p']=='ncauk' and re.search('Film|Multimedia|20th|Ever',r['c']): r['m']=0
for r in A:
    if r['p']=='ennie' and r['l']:
        n=lambda x: re.sub(r'[^a-z0-9]|roleplaying|role playing|rpg|game|core|rulebook|artpunk|book|the','',re.sub(r'\(.*?\)','',x).lower())
        if n(r['l'][3:])!=n(r['t']): r['l']=None
# Origins: righe andate a capo nei PDF ufficiali
OR=[(1995,'Dragon Magazine','Best Professional Game Magazine','Dragon Magazine','TSR'),(1995,'The Duelist','Best Professional Game Magazine','The Duelist','Wizards of the Coast'),(1995,'Shadis Magazine','Best Professional Game Magazine','Shadis Magazine','Alderac Entertainment Group'),
(1995,'AD&D: Planescape Campaign TSR Setting',None,'AD&D: Planescape Campaign Setting','TSR'),(1996,'Middle-earth','Best Play-By-Mail Game','Middle-earth','Game Systems'),(1996,'Illuminati','Best Play-By-Mail Game','Illuminati','Flying Buffalo'),
(1996,'BattleTech: Tech',None,'BattleTech: Tech Readout 3058','FASA'),(1996,'Readout 3058',None,None,None),(1996,'Mage: The Ascension Tarot Deck','Best Game Accessory','Mage: The Ascension Tarot Deck','White Wolf Game Studio'),
(1997,'Legend of the Five',None,'Legend of the Five Rings: Battle of Beiden Pass','Five Rings Publishing'),(1997,'Rings: Battle of',None,None,None),(1997,'Beiden Pass',None,None,None),(1997,'Lunch Money','Best Card Game','Lunch Money','Atlas Games'),(1997,'Mythos','Best Card Game','Mythos','Chaosium'),
(1997,'Wild West Hollow 25mm House',None,'Wild West Hollow 25mm House','Tactical Conflict Systems'),(1997,'Avalon Hill','Best Military / Strategy Computer Game','Wooden Ships & Iron Men','Avalon Hill'),(1998,'Firaxis','Best Strategy Computer Game','Sid Meier’s Gettysburg','Firaxis'),(1999,'Blizzard / Havas','Best Strategy Computer Game','Starcraft','Blizzard / Havas'),
(2000,'Just a Tad Beyond Innsmouth Chaosium',None,'Just a Tad Beyond Innsmouth','Chaosium'),(2003,'A Game of Thrones: Westeros Fantasy Flight Games Edition',None,'A Game of Thrones: Westeros Edition','Fantasy Flight Games'),(2006,'Magic the Gathering: Ravnica Wizards of the Coast - City of Guilds',None,'Magic the Gathering: Ravnica - City of Guilds','Wizards of the Coast'),
(2007,'Command & Colors: Ancients GMT Games',None,'Command & Colors: Ancients','GMT Games'),(2008,'Hero Games','Best Fiction Publication','Astounding Hero Tales','Hero Games'),(2010,'Wings of War: WWII, Deluxe Nexus Editrice Edition',None,'Wings of War: WWII, Deluxe Edition','Nexus Editrice'),
(2010,'Kenzer & Company','Best Game Accessory','Knights of the Dinner Table','Kenzer & Company'),(2010,'Catalyst Game Labs','Best Game-Related Book','BattleTech: 25 Years of Art & Fiction','Catalyst Game Labs'),(2011,'The Dresden Files: Your Story Evil Hat Productions',None,'The Dresden Files: Your Story','Evil Hat Productions'),(2025,'Land Eem',None,'Land of Eem','Exalted Funeral')]
ei={(r['c'],r['t']) for r in A if r['p']=='eisner' and r['y']==2025}
A=[r for r in A if not (r['p']=='eisner' and r['y']==2026 and (r['c'],r['t']) in ei and 'Bellaire' not in r['t'])]
for y,t,c,nt,ed in OR:
    q=[r for r in A if r['p']=='origins' and r['y']==y and re.sub(r'\s+',' ',r['t']).strip(' ,;')==t]
    assert q,(y,t)
    for r in q:
        if nt is None: r['t']=''
        else: r['t'],r['ed']=nt,ed; r['c']=c or r['c']
# Eisner: "Autore, opere (editore); altre opere (editore)" era stato spezzato in più vincitori
T_=[];pr=None
for r in A:
    if r['p']=='eisner' and r['z'] and 'Hall' not in r['c']:
        if pr and (pr['y'],pr['c'])==(r['y'],r['c']) and r['t'].strip() not in('Bronwyn Taggart','Frank Quitely'):
            pr['n']=(pr['n'] or 'per ').rstrip()+('; ' if pr['n'] else ' ')+r['t']+(', '+r['n'][4:] if r['n'].startswith('per ') else '')+(' ('+r['ed']+')' if r['ed'] else ''); continue
        if r['ed'] and r['n']: r['n']+=' ('+r['ed']+')'; r['ed']=''
        pr=r
    else: pr=None
    T_.append(r)
A=T_
for r in A:
    if r['p']=='eisner' and r['y']==2013 and r['t']=='David Aja' and 'Samnee' in r['n']: r['n']='per Hawkeye (Marvel)'; A.append(dict(r,t='Chris Samnee',n='per Daredevil (Marvel); Rocketeer: Cargo of Doom (IDW)')); break
GC={'G':'per la grafica','S':'per il sonoro','I':'per l’innovazione'}
for r in A:
    r['t']=re.sub(r'^\(tie\) ','',r['t'])
    if r['p']=='eisner': r['t']=re.sub(r'^([^“]+),?” in (.+)$',r'\1, in \2',r['t']).replace(',,',',')
    if r['p']=='gca':
        m=re.match(r'^\(([^)]+)\) (.+)$',r['t'])
        if m: r['t']=m[2]; r['n']=GC.get(m[1],m[1])
    if r['p']=='vga' and r['t'].count('"')==1: r['t']='"'+r['t']
    if r['p']=='joystick' and r['t'].count('"')==1: r['t']+='"'
    if r['p']=='micheluzzi': r['t']=re.sub(r'\s*[–-]$','',r['t'])
    if r['p']=='indierpg': r['t']=re.sub(r' edited$','',r['t'])
for r in A:
    if r['t'].count('“')==r['t'].count('”')+1: r['t']+='”'
    if r['p']=='eisner' and r['t'].count('”')==r['t'].count('“')+1: r['t']='“'+r['t']
NO=re.compile(r"^(\(?no award|inget|ingen|ej utdelad|not? award|no winner|non (attribu|assegn|décern)|nicht vergeben|keine? preis|desierto|não (houve|atrib)|ei jaettu|vacant|n/?a$|none$|niet uitgereikt|cancelled|-+$|–+$|tba$|tbd$)|Ignatz Awards cancelled",re.I)
A=[r for r in A if not NO.search(r['t']) and not (r['p']=='adamson' and r['t'].startswith('(The Swedish'))]
A=[r for r in A if not (r['p']=='shuster' and r['t'].startswith('-19')) and not (r['p']=='adamson' and r['t'].startswith('Academy of Comic Art 20th'))]
# indirizzi web fuori dagli autori e dagli editori; stessa opera, stessa categoria, autori diversi = un vincitore solo
UR=re.compile(r'[,:]?\s*(https?://|www\.)\S+',re.I)
for r in A:
    if r['p']!='dep':
        for k in('au','ed'): r[k]=UR.sub('',r[k]).strip(' ,;:')
uni={};Q=[]
for r in A:
    k=(r['p'],r['y'],r['c'],re.sub(r'\s+',' ',r['t']).strip(' ,;').lower())
    if k in uni and not r['z']:
        q=uni[k]; gia=q['au'].lower()
        nuovi=[a for a in re.split(r',\s*|\s+and\s+',r['au']) if a.strip() and a.strip().lower() not in gia]
        if nuovi: q['au']=', '.join([x for x in [q['au']]+nuovi if x])
        q['l']=q['l'] or r['l']; continue
    if not r['z']: uni[k]=r
    Q.append(r)
A=Q
# ricontrollo del 23/12: elenco dei presidenti NCS finito nei Reuben, motivazioni al posto dei nomi, "Titolo by Autore"
A=[r for r in A if not (r['p']=='reuben' and re.match(r'(19|20)\d\d ',r['t']))]
DJ={2001:('Peter Adkison','fondatore di Wizards of the Coast',1),2002:('Sorcerer','Ron Edwards',0),2003:None,2004:('My Life with Master','Paul Czege',0),2005:('Ticket to Ride','Alan R. Moon',0),2006:('Irish Game Convention Charity Auctions','aste benefiche di Gaelcon e Warpcon',1),
2007:('The Great Pendragon Campaign','Greg Stafford',0),2008:None,2009:('Dominion','Donald X. Vaccarino',0),2010:('BoardGameGeek','Scott Alden, Derk Solko',0),2011:('Fiasco','Jason Morningstar',0),2012:('Nordic Larp','Jaakko Stenros, Markus Montola',0),2013:('Tabletop','Wil Wheaton',0),2014:('Hillfolk','Robin D. Laws',0),
2015:('The Guide to Glorantha','Greg Stafford, Sandy Petersen, Jeff Richard',0),2016:('Eric Lang','autore di giochi',1),2017:('Gen Con','la fiera dove si consegna il premio',1),2018:('Actual Play','il movimento di chi registra e trasmette le proprie partite di ruolo',1),2019:('Star Crossed','Alex Roberts',0),
2020:('Black Excellence in Gaming','a più di venti professionisti neri del settore',1),2021:('NIBCARD Games','editore nigeriano',1),2022:('Ajit George','per il suo impegno per un settore più rappresentativo',1),2023:('Coyote & Crow','Connor Alexander',0),2024:('United Paizo Workers','il sindacato dei lavoratori di Paizo',1),2025:None,2026:('Mischief Toy Store','negozio di St. Paul, Minnesota, per il suo attivismo',1)}
DK={2003:[('Jordan Weisman','fondatore di FASA e WizKids',1),('Nobilis, seconda edizione','',0)],2008:[('Grey Ranks','Jason Morningstar',0),('Wolfgang Baur','per il modello Open Design',1)],2025:[('Daybreak','',0),('Rose Estes','autrice dei libri Endless Quest',1)]}
Q=[]
for r in A:
    p,y,t=r['p'],r['y'],r['t'].strip()
    if p=='djones':
        if 'merging' in r['c'].lower() or re.match(r'^(Jeeyon|momatoes|Anthony J|Quinn|Ashraf|Glaiza)',t): r['z']=1; Q.append(r); continue
        for a in (DK.get(y) or [DJ[y]]): Q.append(dict(r,t=a[0],au='' if a[2] else a[1],n=a[1] if a[2] else '',z=a[2]))
        continue
    if p in('tezuka','bungeishunju','jca') and r['au'] and re.match(r'(the|a|for|his|her) [a-z]',t) and 'trilogy' not in t:
        r['n']='per '+re.sub(r'^for ','',t)+(' '+r['ed'] if r['ed'] else ''); r['t'],r['au'],r['ed'],r['z']=r['au'],'','',1
    elif p=='tezuka' and 'trilogy Bocchan' in t: r['t']='Bocchan no Jidai'
    elif p=='tezuka' and t.startswith('Hanagami'): r['t'],r['au']='Hanagami Sharaku','Kei Ichinoseki'; Q.append(dict(r,t='Yotsuba&!',au='Kiyohiko Azuma',l=None))
    elif p=='jca' and t=='Man is Manure': r['t'],r['au']='Man is Manure, Woman is Splendid','Yoshimi Numajiri'
    elif p=='jca' and (m:=re.match(r'(Caricatures / political cartoons|Personal exhibition) by ([^(]+)',t)): r['t'],r['n'],r['z']=m[2].strip(),'per '+{'C':'caricature e vignette politiche','P':'una mostra personale'}[t[0]],1
    elif p=='harvey' and (m:=re.match(r'(.+?) by (.+)$',t)) and y<2010: r['t'],r['n'],r['au']=m[1],'a cura di '+r['au'] if r['au'] else '',m[2]
    elif p=='eisner' and (m:=re.match(r'(.+?) by (Neil Gaiman|E\.C\. Segar)$',t)): r['t'],r['au']=m[1],m[2]+', '+r['au']
    elif p=='gdca' and t.endswith(' by Sandfall Interactive'): r['t']=t[:-24]
    elif p=='ennie' and (m:=re.match(r'(.+) by ((?:Green Ronin|Paizo|Black Industries|Catalyst|Zak S).*)$',t)): r['t'],r['ed']=m[1],{'Green Ronin':'Green Ronin Publishing'}.get(m[2],m[2])
    elif p=='eagle': r['t']=re.sub(r'^1999: |, edited$','',t)
    elif p=='ncauk' and (m:=re.match(r'\(sponsored by [^)]+\): (.+)$',t)): r['t'],r['z']=m[1],1
    elif p=='alley' and '; ' not in t and (m:=re.match(r'"?(.+?)"?(?: Showcase #55)?"?,? (?:both |edited )?by ([A-Z][^"]+)$',t)):
        r['t']=m[1].strip('", '); a=m[2]
        k=re.search(r'(?:,? (?:in|from) |, )(The [A-Z].*|Tales of .*|Strange .*|Flash Gordon.*|Amazing .*|Tower of .*)$|\(([^)]*#\d+[^)]*)\)$',a)
        if k: r['n']='in '+(k[1] or k[2]); a=a[:k.start()]
        r['au']=a.strip(' ,(')
        if r['z'] and re.search(r'cartoonist|artist|writer|editor|hall',r['c'],re.I): r['z']=0
    if p=='ncauk' and t.lower().startswith('(sponsored') and not r['z']:
        m=re.match(r"[^)]*\): (.+?)(?: by (.+)| \((.+?)\)(?: — (.+))?)?$",r['au']); r['t'],r['au'],r['ed']=m[1],m[2] or m[3] or '',m[4] or ''
    if p=='alley' and re.search('improve|worst',r['c'],re.I): continue
    if p=='glyph' and ';' in t: a,b_=[x.strip() for x in t.split(';',1)]; r['t'],r['au']=a,', '.join(x for x in (b_,r['au']) if x)
    r['t']=r['t'].rstrip('}'); r['n']=r['n'].replace(',,',','); r['t']=r['t'].replace(',,',',')
    if p=='reuben' and (m:=re.match(r'^per (.+?)\)(?: \((\w+)\))?,? and ([^(]+?) \((.+?)\)?(?: \((\w+)\)?)?$',r['n'])):
        r['n']='per '+m[1]+(' ('+m[2]+')' if m[2] else ''); Q.append(dict(r,t=m[3].strip(),n='per '+m[4]+(' ('+m[5]+')' if m[5] else ''),l=None))
    Q.append(r)
A=[r for r in Q if not NO.search(r['t'])]
def bil(x): # parentesi rimaste aperte o chiuse a metà
    o='';d=0
    for c in x:
        if c==')' and not d: continue
        d+=(c=='(')-(c==')'); o+=c
    return o+')'*d
Q=[]
for r in A:
    r['n']=bil(r['n']); r['t']=re.sub(r'\[link removed\]|\s*\[si:\]','',r['t'])
    if r['p']=='reuben' and r['n'].startswith('per Jr.'): r['t']+=' Jr.'; r['n']='per '+r['n'][7:].strip(' ()')
    if r['p']=='adhemar' and r['y']==2003 and r['t']=='Dick Matena': r['n']='per De Avonden'
    if r['p']=='stripschap' and r['y']==1976 and 'en Jij' in r['n']: r['n']='per Guus Slim'; Q.append(dict(r,t='Jijé',n='per Jerry Spring',l=None))
    if r['p']=='eisner' and ' and Mike Carlin, ' in r['n']: a,b_=r['n'].split(' and Mike Carlin, '); r['n']=a; Q.append(dict(r,t='Mike Carlin',n='per '+b_,l=None))
    if r['p']=='mediaarts' and r['t'].startswith('Nee mama'): r['t'],r['au']='Nee mama (My Dear Mom)','Aoi Ikebe'
    if r['p']=='alley' and r['y']==1961 and '[by' in r['t']: r['t'],r['au']='Flash of Two Worlds (The Flash #123)','Gardner Fox & Carmine Infantino'
    Q.append(r)
A=Q
S=set(); O=[]
for r in A:
    for k in('t','au','ed','n','c'):
        r[k]=re.sub(r'\s+',' ',r.get(k) or '').replace('\xad','').strip(' ,;')
    if r['t'].count('(')>r['t'].count(')'): r['t']+=')'
    if r['n'].count('(')>r['n'].count(')'): r['n']+=')'
    k=(r['p'],r['y'],r['c'],r['t'],r['au'])
    if k in S or not r['t']: continue
    S.add(k); O.append(r)
json.dump(O,open(CART+'tutto.json','w'),ensure_ascii=False)
print(len(O),Counter(r['a'] for r in O),len({r['p'] for r in O}))
print('strani:',[ (r['p'],r['y'],r['t'][:60]) for r in O if len(r['t'])>110][:30]); print(sum(len(r['t'])>110 for r in O), 'anni',min(r['y'] for r in O),max(r['y'] for r in O))
