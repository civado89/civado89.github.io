# uniti.json (tutti i vincitori) + schede dei premi + wikidata.json -> dati.js
import json,re,sys,datetime,unicodedata,urllib.parse
from scarica import CART,QUI,H,ANNO
from collections import Counter,defaultdict
OUT=sys.argv[1]; OGGI=datetime.date.today()
LINGUE=json.load(open(CART+'lingue.json')) # quante Wikipedia hanno la voce: fissato alla creazione, così l'importanza non cambia da sola
R=json.load(open(CART+'uniti.json'))
RX=lambda s: re.compile(s,re.I)
COM=[]
TB=[('Bambini',RX(r'kinder|bambin|enfant|barn|lasten|infantil|dzieci|children|kids|junior|benjamin|cadet|early gamers')),('Espansioni',RX('expansion|supplement for an')),('Solitario',RX('solo|solitario')),('Due giocatori',RX(r'\b2.player|two.player|due giocatori|für zwei|dwóch|two-player')),
 ('Giochi di ruolo',RX(r'role.play|\brpg\b|adventure|supplement|setting|monster|d20|campaign|indie game of|cartograph|organized play|^best rules$|^best writing|gioco di ruolo|przygodowa|game master|dungeon|streaming|gdr|community content|^product of|electronic book|^best game$|aid|accessory')),
 ('Wargame e simulazioni',RX('wargame|war game|world war|historical|simulazione|simulation|pre-20th|20th century|napoleon|dunnigan|magazine game|post.world|military|battle|modern-day|ancient')),('Miniature',RX('miniature')),
 ('Carte',RX(r'\bcard|mit karten|kart|collectible|trading')),('Party e parole',RX(r'party|freunden|convivial|lettres|quiz|für viele|imprezow|ambiance')),('Cooperativi',RX('co-?op')),('Grafica, produzione e regolamento',RX(r'graphic|artwork|\bart\b|artistic|grafi|production|presentation|layout|regolamento|ładniejsz|theming|components|cover')),
 ('Innovazione e autori emergenti',RX('innovat|new designer|small publisher|emerging|meccanica|innospiel|debut|prototyp')),
 ('Carriera e persone',RX('carriera|hall of fame|designer of|publisher|person|autor roku|scroll|company|podcast|blog|website|magazine|online content|author')),
 ('Famiglia',RX('famil|perhe|rodzin|welcoming|light|casual|débutants')),('Esperti e strategia',RX('strateg|expert|kenner|heavy|medium|esperti|complex|confirmés|ekspert|adulti|zaawans|initié|tactique|tactical|thematic'))]
TV=[('Più atteso',RX('anticipated|most wanted|best of show')),('Carriera e persone',RX(r'lifetime|pioneer|hall of fame|person of|honorary|ambassador|legend|personality|andrew yoon|career|fellowship|andrew|games journalism|content creator|esports player|coach|host|journalis|trailblazer')),('Esport e streaming',RX('esport|e-sport|streamer|creator')),
 ('Musica e audio',RX(r'music|audio|sound|score|song|suono|musica|colonna')),('Narrativa e scrittura',RX(r'narrat|writing|story|storia|sceneggiat|script|character|npc|setting|puzzle\b.*(best individual)|individual pc')),('Interpretazione',RX(r'perform|acting|voice|actor|actress')),
 ('Arte, grafica e animazione',RX(r'visual|\bart\b|artist|graphi|grafik|animation|art direction|cutscene|costume|grafica|cinema')),('Indipendenti',RX(r'indie|independent|indipend|nuovo award|seumas|self.?published|small')),('Esordi e studenti',RX(r'debut|student|nachwuchs|newcomer|breakthrough|esordi|future award|konzept|prototyp|hochschul')),
 ('Impatto sociale',RX(r'impact|serious|beyond|accessib|education|lernspiel|cultural|citizens|learning')),('VR e realtà mista',RX(r'\bvr\b|\bar\b|immersive|virtual')),('Famiglia e bambini',RX(r'famil|kinder|jugend|kids|child|bambin')),
 ('Studi ed editori',RX(r'studio|publisher|software house|developer of|hardware|peripheral|platform|company|editore')),
 ('Mobile e portatile',RX(r'mobile|handheld|\bgo\b|smartphone|portable|mobil')),('Multigiocatore e online',RX(r'multiplay|online|mmo|massively|ongoing|evolving|community|service|live|friends|coop|co-op|labor of love|persistent')),
 ('Ruolo e avventura',RX(r'role|rpg|rollen|adventure|abenteuer|avventur')),('Azione e combattimento',RX(r'action|fight|shoot|azione|beat')),('Sport e corse',RX(r'sport|racing|driv|corse|simulator')),('Strategia, simulazione e rompicapo',RX(r'strateg|simulat|puzzle|casual|social|rompicapo')),
 ('Tecnica e innovazione',RX(r'tech|innovat|engineer|programm|use of|graphics engine|implementation|medium')),('Design e regia',RX(r'design|direction|gameplay|game mechanic|creativ|original|regia|puzzles')),
 ('Per piattaforma',RX(r'\bpc\b|console|playstation|xbox|nintendo|wii|computer|arcade|downloadable|electronic|sega|coin-op|standalone|computerspiel|ps\d')),('Per provenienza',RX(r'japanese|overseas|british|international|deutsch|czech|italian|danish|european|national'))]
TF=[('Premi alla carriera e hall of fame',RX(r"hall of fame|lifetime|career|lebenswerk|carriera|mestre|trayectoria|carrera|maestr|grande contribui|pantera|guld|golden adamson|honor|heders|mini-adamson|roll of hono|vita per|pioneer|que amamos|gran premio del sal|ville d'angoul|reuben award \(|unghunden|achievement award|trentenaire|homenag")),
 ('Saggistica e critica',RX(r"saggist|comics.related (book|period|publ)|academic|scholarly|sekundär|sobre quadrinhos|about comics|journalis(?!tic)|divulg|critico|attività critica|book about|fanzine|publication about|revista$|magazine|berichterstattung|speciali(st|zed) comics pub")),
 ('Traduzione',RX('traduzione|traduction|konishi|traduttore')),
 ('Manga',RX(r'manga|shōnen|shōjo|shounen|seinen|shojo|asia')),('Webcomic e digitale',RX(r'web|digital|online|on-line|e-zine|internet')),
 ('Ragazzi',RX(r'kids|kinder|jeunesse|ragazzi|bambini|children|young|teen|infant|juven|early readers|giovani letture|scolaire|ados|jugend|dragon award|egghead|younger')),
 ('Opera straniera',RX(r'foreign|estrang|extranj|stranier|estero|étranger|international|översatta|translated|européen|european|u\.s\. edition|spotlight|global')),
 ('Ristampe, classici e patrimonio',RX(r'reprint|archival|classic|klassik|clássic|patrimoine|riedizion|rescate|previously published|patrimonio|ristampa|clásic')),
 ('Colore, lettering e copertine',RX(r'colou?r|letter|cover|copertin|portada|couverture|letrist|ink|lettrage|affiche')),
 ('Sceneggiatura',RX(r'writer(?!/artist)|sceneggia|sceno|szenari|roteirist|guion|scénari|goscinny|script|screenplay|soggett|lob$')),
 ('Disegno',RX(r'artist|disegn|dessin|dibuj|desenhist|artwork|pencil|draw|zeichn|illustrat|painter|arte-final|graphi(?!c (novel|album|story))|ilustrador')),
 ('Vignette, strisce e umorismo',RX(r'strip|humou?r|cartoon|cartun|chargist|funny|tira|gag|charge|caricat|cartum|panel|komisch|umorist|comique|editorial|sports|greeting|special features|newspaper')),
 ('Esordienti',RX(r'new talent|newcomer|debut|opera prima|esordient|jeune|jeunes|révélation|revelação|revelación|novo talento|rising|emerging|spotlight|espoir|découverte|nipper|new creator|new face|wider recognition|encouragement|debüt|promising|förder|studentisch|scuola|newbie')),
 ('Storie brevi',RX(r'short|single issue|single story|breve|courte|corta|kurz|one-shot|individual story|minicomic|one shot|short work|single comic|racconto|outstanding story|comic-book story')),
 ('Serie',RX(r'series|serie|série|continued|ongoing|minissérie|feature|shinsha|reihe|title$|seriado|limited|revista|recurrent')),
 ('Antologie e raccolte',RX(r'antholog|collection|antolog|publicação mix|graphic album.*reprint|compilation|raccolta')),
 ('Indipendenti e autoproduzioni',RX(r'fanzine|independ|indipend|autoprod|self|small|eigenpub|alternativ|zine|micro|gene day')),
 ('Non fiction e temi',RX(r'reality|journalist|biograph|non-?fiction|histor|sachcomic|memoir|écolog|citoyenne|reportage|polar|crime|horror|sf|fantas|superhero|superhelden|romance|erót|aventura|terror|adapta')),
 ('Editori e progetti',RX(r'publisher|editor|editore|éditeur|publication design|presentation|projeto|iniziativa|editorial|retailer|casa editrice|produkt')),
 ('Personaggi',RX(r'character|hero|villain|personagem|personaggio|group|team')),('Cinema, TV e altro',RX(r'movie|film|\btv\b|video|animat|anime|merchandise|dvd|toy|action figure|album$.*music|cd')),('Graphic novel e volumi',RX(r'graphic novel|album|book|volume|livro|romanzo grafico|obra|opera|edição especial|comic'))]
VID=RX(r'video ?game|computer game|board game app|electronic game|^best software$|game app')
from tl import tipolibro
from tipicinema import tipocinema,PERSONE
def tipo(a,r):
    c=r['c']
    if a=='l': return tipolibro(r)
    if a=='c': return tipocinema(r)
    if r['m']: return 'Miglior gioco' if a!='f' else ('Premi alla carriera e hall of fame' if r['z'] else 'Miglior opera')
    if a=='f' and r['z'] and r['p'] in('ugiancu','papersera','lob','aace','puupaahattu','adamson','stripschap','adhemar'): return 'Premi alla carriera e hall of fame'
    if a=='b' and re.search(r'^Spiele Hit für Familien|Familie$',c): return 'Famiglia'
    for n,x in {'b':TB,'v':TV,'f':TF}[a]:
        if x.search(c): return n
    if a=='b' and re.search(r'play.by.mail|dtp|print & play|free ',c,re.I): return 'Print & play, gratuiti e per posta'
    if a=='b' and re.search(r'reprint|decenn|classic',c,re.I): return 'Ristampe e classici'
    if a=='b' and re.search(r'fiction|novel|short work|periodical|publication|fan site|fan product|regalia|software|reviews|related writ',c,re.I): return 'Editoria e prodotti collegati'
    if a=='b' and re.search(r'abstract|sci-fi|fantasy|constructible|constructable|euro|gateway|filler|puzzle|1900|collect|huvudbry|tematyczn|d’Or du jeu|nouveau',c,re.I): return 'Per genere'
    if re.search(r'audience|public|player|gracz|gamer.?s.? choice|fan|people|voters|lecteurs|user|choice',c,re.I): return 'Premi del pubblico'
    if a=='v' and re.search(r'remake|remaster|dlc|expansion|adapt|based on|still playing|adattament',c,re.I): return 'Remake, espansioni e adattamenti'
    if a=='v' and re.search(r'world|spielewelt|universe|inszenierung|environment|interactiv|moving|cast|ruolo',c,re.I): return 'Design e regia'
    if a=='v' and re.search(r'browser|wireless|cellular|konsolen|ios|deck|gamecube|hand-held|system|download|app\b|web|software|network',c,re.I): return 'Per piattaforma'
    if a=='v' and re.search(r'outstanding contrib|icon|honorific|gamer|spieler|god|individual|talent|vixen|jahres',c,re.I): return 'Carriera e persone'
    if a=='v' and re.search(r'förder|new wave|hope|debüt|to watch|early access|förderpreis',c,re.I): return 'Esordi e studenti'
    if a=='f' and re.search(r'mix|charg|cartun',c,re.I): return 'Vignette, strisce e umorismo'
    if a=='f' and re.search(r'autore unico|autor/a|autore/|scenario|dialogue|creator',c,re.I): return 'Autori'
    if a=='f' and re.search(r'avenir|graine|stipend|yale|break',c,re.I): return 'Esordienti'
    if a=='f' and re.search(r'serialized|full-length|fic[cç]',c,re.I): return 'Serie'
    return 'Premi speciali, giuria e menzioni' if a=='f' or re.search(r'spec|jur|sonder|excellence|award|prix|sales|achiev|side|wyró|förder|spezial|vanguard|joker|bizkaia',c,re.I) else 'Altri riconoscimenti'
# --- premi: punteggio
def langs(pp):
    n=0
    for x in pp:
        if re.search(r'=\d+$',x): n=max(n,int(x.rsplit('=',1)[1])); continue
        l,t=x.split(':',1)
        try: s=open(f"{H}{l}/{t.replace('/','%2F').replace(' ','_')}.html").read()
        except FileNotFoundError: print('manca',x); continue
        n=max(n,s.count('class="interlanguage-link-target"')+1)
    return n
UFF={'eisner':'https://www.comic-con.org/awards/eisner-awards/','harvey':'https://www.harveyawards.com/','lucca':'https://www.luccacomicsandgames.com/it/awards/','origins':'https://www.originsawards.net/','iga':'https://www.internationalgamersawards.net/','dicetower':'https://dicetower.com/','gda':'https://www.giocodellanno.it/','bos':'https://www.giocodellanno.it/','bgoty':'https://boardgameoftheyear.org/','sdj':'https://www.spiel-des-jahres.de/','gra':'https://planszowagraroku.pl/zwyciezcy/','jda':'https://premiojda.es','dsp':'https://spiel-essen.de/de/programm/dsp/deutscher-spielepreis-historie','bgq':'https://www.boardgamequest.com/board-game-quest-awards/','atta':'https://americantabletopawards.com/','diamant':'https://lediamantdor.com/'}
for r in R:
    if VID.search(r['c']) and r['a']=='b': r['a']='v'
pos=defaultdict(list)
for r in R: pos[r['p']].append(r)
P=[]; LV=['Massima','Alta','Media','Minore']
META=[l for f in('meta.txt','meta_l1.txt','meta_l2.txt','meta_c.txt') for l in open(QUI+f) if l.strip()]
for l in META:
    i,nome,paese,dal,al,G,Rf,chi,nota,wk=l.rstrip('\n').split('|'); wk=[w for w in wk.split(';') if w]
    v=pos[i]; dal=int(dal); fine=int(al) if al else ANNO
    gen='List of' in ' '.join(wk) and len(wk)==1
    dur=fine-dal+1; D=3 if dur>=30 else 2 if dur>=15 else 1 if dur>=5 else 0
    n=LINGUE[i] if i in LINGUE else 0 if gen else langs(wk) if wk else 0; Po=3 if n>=15 else 2 if n>=7 else 1 if n>=3 else 0
    G,Rf=int(G),int(Rf); tot=D+Po+G+2*Rf; lv=3
    ys=sorted({r['y'] for r in v}); 
    P.append(dict(id=i,n=nome,pa=paese,d=dal,f=int(al) if al else 0,lv=lv,cd=0 if G==1 and re.match(r'(La )?(Redazion|Rivista Electronic)',chi) else G,pt=[D,Po,G,Rf,tot],dur=dur,ling=n,chi=chi,nota=nota,w=[re.sub(r'=\d+$','',x) for x in wk],u=UFF.get(i,''),y=[ys[0],ys[-1],len(ys)],k=len(v)))
# importanza: dentro ogni ambito il 10% dei premi col punteggio più alto è «Massima», il 20% successivo «Alta», il 30% «Media», il resto «Minore»
# a pari punti passa avanti, nell'ordine: riferimento, chi decide, lingue su Wikipedia, anni di vita
QUOTE=(.1,.3,.6)
AMB='bvflc'; NEL=defaultdict(list)
for p in P: p['am']=AMB.index(Counter(r['a'] for r in pos[p['id']]).most_common(1)[0][0]); NEL[p['am']].append(p) # un premio con più ambiti conta in quello dove ha più vincitori
for g in NEL.values():
    g.sort(key=lambda p:(-p['pt'][4],-p['pt'][3],-p['pt'][2],-p['ling'],-p['dur'],p['n']))
    for i,p in enumerate(g): p['po']=[i+1,len(g)]; p['lv']=sum(i>=round(q*len(g)) for q in QUOTE)
P.sort(key=lambda p:(p['lv'],-p['pt'][4],-p['dur'],p['n']))
UFF={k:v for k,v in UFF.items()}; assert not [k for k in UFF if k not in {p['id'] for p in P}],[k for k in UFF if k not in {p['id'] for p in P}]
print('senza fonte',[p['id'] for p in P if not p['w'] and not p['u']])
PI={p['id']:k for k,p in enumerate(P)}
assert len(PI)==len(P),'due premi con la stessa sigla'
# --- opere: chiave unica fra le lingue
BL={'Q5','Q1114461','Q15632617','Q95074','Q4167410','Q515','Q2085381','Q1320047','Q210167','Q1137109','Q6881511','Q4830453','Q783794','Q891723','Q41298','Q1004','Q8274','Q4167836','Q13406463','Q196600','Q3658341','Q15773317','Q15773347','Q80447738','Q1569167','Q28020127','Q21191270','Q7725634','Q571','Q11424','Q5398426','Q3297186','Q1616075','Q105420','Q2188189','Q61220733'}
WD={k:(v[0],set(v[1].split()),v[2],v[3],v[4]) for k,v in json.load(open(QUI+'../wikidata.json')).items() if v[0]}
WC={k:v for k,v in json.load(open(QUI+'../wikidata_c.json')).items() if v[0]} # cinema: [Q, tipi, inglese, italiano, [], anno di uscita, registi]
def nz(t):
    t=unicodedata.normalize('NFKD',t.lower().replace('ß','ss').replace('’',"'").replace('ø','o').replace('æ','ae')); t=''.join(c for c in t if not unicodedata.combining(c))
    t=re.sub(r"\s*[,:–-]?\s*\(?\b(vol(ume|\.)?s?|tomes?|t\.|book|band|teil|nn?\.|nº|n°|no\.|issues?|part|libro|#)\s*#?\d[\d\s,\-–&+to/et]*\)?.*$",'',t); t=re.sub(r'#\d.*$','',t); t=t.replace('&',' and ')
    t=re.sub(r"[^\w\s]",' ',t); t=re.sub(r'^(the|a|an|la|le|les|l|il|lo|i|gli|el|los|las|der|die|das|o|os|as|de|het|den) ','',t.strip()); return re.sub(r'\s+','',t)
def forme(t):
    m=re.match(r'^(.+?)\s*\(([^()]+)\)$',t); return [t]+([m[1],m[2]] if m else [])
BLL={'Q5','Q18340514','Q13406463','Q41298','Q15773347','Q95074','Q4167410','Q43229','Q1631107','Q24706','Q188451','Q11514315','Q86860','Q22222786','Q571_'}
SERIE={'Q277759','Q1667921','Q13593966','Q9197378','Q27888335','Q149010','Q867335','Q3297186','Q14406742'}
LETT={'Q7725634','Q47461344','Q3331189','Q58483083','Q116476516','Q725377','Q20540385'}
def cogn(au):
    a=re.split(r',| e | and | & | y | und | et | con ',re.sub(r'\s*\([^)]*\)','',au))[0].strip(); a=re.sub(r'\s+(Jr\.?|Sr\.?|III|II)$','',a); p_=re.split(r'\s+',a); w=nz(p_[-1])+(nz(p_[0])[:1] if len(p_)>1 else '') if a else ''
    return w
def nl(t): return nz(re.split(r'(?<=\w{4})\s*[:.] ',re.sub(r'\s*\([^)]*\)$','',t))[0])
def simile(t,w):
    a,b=nz(t),[nz(re.sub(r'\s*\([^)]*\)$','',x)) for x in w if x]; return any(x and (x in a or a in x) for x in b)
FILM={'Q11424','Q24862','Q202866','Q17517379','Q20650540','Q506240','Q1259759','Q24856','Q5398426','Q21191270','Q7725634_','Q29168811','Q526877','Q581714','Q18011172','Q22808320_','Q226730','Q93204','Q117467246','Q3464665','Q122914758','Q21198342'}
CN=defaultdict(dict) # titolo -> {Q: anno di uscita}
def filmq(r):
    w=WC.get(r['l'] or '')
    if not w or w[5] and w[5]-r['y']>1 and r['p']!='nfaindia': return None
    if not set(w[1].split())&FILM and not simile(r['t'],[w[2],w[3],r['l'][3:]]): return None
    if set(w[1].split())&{'Q5','Q4167410','Q13406463','Q15773347','Q15632617','Q95074'}: return None
    return w[0]
for r in R:
    if r['a']=='c' and not r['z']:
        q=filmq(r)
        if q and set(WC[r['l']][1].split())&FILM:
            w=WC[r['l']]
            for x in (r['t'],w[2],w[3],re.sub(r'\s*\([^)]*\)$','',r['l'][3:])):
                if x: CN[nz(x)].setdefault(q,w[5] or r['y'])
SOLI=defaultdict(set)
def chiavefilm(r):
    q=filmq(r)
    if q and set(WC[r['l']][1].split())&FILM: return 'c'+q
    for f in forme(r['t']): # niente collegamento, o collegamento alla colonna sonora, al romanzo, al personaggio: si cerca il film per titolo e anno
        c=[(abs(r['y']-y),q) for q,y in CN.get(nz(f),{}).items() if -1<=r['y']-y<=3]
        if c: return 'c'+min(c)[1]
    if q: return 'c'+q
    n=nz(r['t']); y=min((y for y in SOLI[n] if abs(y-r['y'])<=2),default=r['y'],key=lambda y:abs(y-r['y'])); SOLI[n].add(y); return f'c:{n}|{y}'
NOQ={'Il merlo amoroso','His Toy, His Dream, His Rest','The Organized War','The Jolly Christmas Postman','The Mule','Weyr Search','Dragonrider','By Any Other Name','The Manamouki','Different Kinds of Darkness','Wayfarers','Apex','Probability Space',"The Queen's Thief series",'Without Way or Track',"Éclats lumineux du disque d'accrétion",'Los galgos verdugos','May in the Valley of the Rainbow','GO'}; NONSIM=[]; qname=defaultdict(Counter); n2q=defaultdict(Counter)
for r in R:
    r['q']=None
    if r['z'] or not r['l'] or r['a']=='c': continue
    w=WD.get(r['l'])
    if r['a']=='l':
        if not w or w[1]&BLL and not w[1]&LETT: continue
        F=[w[2],w[3],r['l'][3:]]+w[4]
        if (w[1]&SERIE or not w[1]&LETT) and not simile(r['t'],F): continue
        r['q']=w[0]; cg=cogn(r['au'])
        if r['t'] in NOQ: continue
        if not simile(r['t'],F): NONSIM.append((r['l'],r['t'],r['au'],r['p'],r['y']))
        for f in {nz(r['t'])}|({nz(x) for x in F if x and nz(x)}): n2q[('l',f+'|'+cg)][w[0]]+=1
        continue
    if not w or w[1]&BL and not (r['a']=='f' and w[1]&{'Q8274','Q21191270'} and simile(r['t'],[w[2],w[3],r['l'][3:]])): continue
    if r['a']=='f' and not simile(r['t'],[w[2],w[3],r['l'][3:]]) and len(nz(r['t']))>3 and w[1]&{'Q15773347','Q95074'}: continue
    r['q']=w[0]; 
    for f in forme(r['t']): n2q[(r['a'],nz(f))][w[0]]+=1
    n2q[(r['a'],nz(re.sub(r'\s*\([^)]*\)$','',r['l'][3:])))][w[0]]+=1
    for x in w[2:4]:
        if x: n2q[(r['a'],nz(re.sub(r'\s*\([^)]*\)$','',x)))][w[0]]+=1
K={};KN=defaultdict(Counter);KW={}
def piu(c): return min(c,key=lambda t:(-c[t],len(t),t))
def key(r):
    if r['z']: return None
    if r['a']=='c': return chiavefilm(r)
    if r['q']: return r['a']+r['q']
    if r['a']=='l':
        cg=cogn(r['au'])
        c=n2q.get(('l',nz(r['t'])+'|'+cg))
        return 'l'+piu(c) if c else 'l:'+nz(r['t'])+'|'+cg
    for f in forme(r['t']):
        c=n2q.get((r['a'],nz(f)))
        if c and len(nz(f))>3:
            q=piu(c); n=c[q]
            if n>=.6*sum(c.values()): return r['a']+q
    return r['a']+':'+nz(forme(r['t'])[1] if len(forme(r['t']))>1 and r['a']=='b' else r['t'])
for r in R: r['k']=key(r)
# libri: «Titolo» e «Titolo: sottotitolo» dello stesso autore sono lo stesso libro se il titolo breve esiste da solo o i sottotitoli si somigliano
import difflib
BR=defaultdict(lambda: defaultdict(set))
def ha(t): return nl(t)!=nz(t)
for r in R:
    if r['a']=='l' and r['k'] and len(nl(r['t']))>3: BR[(nl(r['t']),cogn(r['au']))][r['k']].add((r['t'],r['y']))
UN={}
for kk,g in BR.items():
    if len(g)<2: continue
    ks=sorted(g,key=lambda k:(k[1]!='Q',k)); base=ks[0]
    for k in ks[1:]:
        if k[1]=='Q' and base[1]=='Q': continue
        ok=False
        for t1,y1 in g[base]:
            for t2,y2 in g[k]:
                if abs(y1-y2)>4: continue
                if not ha(t1) or not ha(t2) or difflib.SequenceMatcher(None,nz(t1),nz(t2)).ratio()>.75 or nz(t1).startswith(nz(t2)) or nz(t2).startswith(nz(t1)): ok=True
        if ok: UN[k]=base
for r in R:
    if r['k'] in UN: r['k']=UN[r['k']]
lab={}
for v in WD.values(): lab[v[0]]=v
labc={v[0]:v for v in WC.values()}
TI=re.compile(r'(; )?titolo italiano «[^»]*»')
grp=defaultdict(list)
for r in R:
    if r['k']: grp[r['k']].append(r)
def registi(k): return ', '.join(x for x in labc[k[1:]][6].split('|')[:3] if x) if k[1:] in labc else ''
def nomeop(k,v):
    q=k[1:]; a=k[0]
    if a=='c':
        w=labc.get(q); c=Counter(r['t'] for r in v); it=[r for r in v if (r['l'] or '').startswith('it:')]
        n=w and (w[3] or w[2]) or piu(Counter(r['t'] for r in it) if it else c)
        n=re.sub(r'\s*\((film|cortometraggio)[^)]*\)$','',n); return [n,registi(k)] if registi(k) else n # titolo e regia
    if q in lab:
        en,it=lab[q][2],lab[q][3]
        c0=piu(Counter(r['t'] for r in v)); tt={nz(x) for r in v for x in forme(r['t'])}
        if a in'bv': return en or c0
        c=Counter(r['t'] for r in v)
        if a=='l': return re.sub(r'\s*\((romanzo|novel|libro|book)[^)]*\)$','',it or en or c0)
        for x in (it,en):
            if x and nz(x) in tt: return x
        return it or en or piu(c)
    c=Counter(re.sub(r',? (vol\.?|volume|tome|t\.) ?\d.*$','',r['t'],flags=re.I) for r in v); return piu(c)
# --- uscita compatta
cats={};C=[];ops={};T=[];righe=[]
TIPI=sorted({tipo(r['a'],r) for r in R}); 
R.sort(key=lambda r:(-r['y'],P[PI[r['p']]]['lv'],PI[r['p']],-r['m'],r['c'],r['t'],r['au']))
for r in R:
    ck=(r['p'],r['c'],r['a'],tipo(r['a'],r),r['m'])
    if ck not in cats: cats[ck]=len(C); C.append([PI[r['p']],r['c'] or 'Premio speciale','bvflc'.index(r['a']),TIPI.index(ck[3]),r['m']])
    ko=-1
    if r['k'] and len(grp[r['k']])>1:
        if r['k'] not in ops:
            ops[r['k']]=len(T); T.append(nomeop(r['k'],grp[r['k']]))
        ko=ops[r['k']]
    if r['a']=='c':
        r['n']=TI.sub('',r['n'])
        if ko<0 and r['k'] and r['k'][1:] in labc: # film con una vittoria sola: titolo italiano e regista restano nella riga
            it=labc[r['k'][1:]][3]
            if it and nz(it)!=nz(r['t']): r['n']+=('; ' if r['n'] else '')+'titolo italiano «'+it+'»'
            if not r['au'] and ck[3] not in PERSONE: r['au']=registi(r['k'])
    l=r['l'] or ''
    if l[3:]==r['t']: l=l[:3] # «en:» da solo: la pagina ha lo stesso titolo
    row=[cats[ck],r['y'],r['t'],r['au'],r['ed'],r['n'],ko,r['z'],l]
    while row and row[-1] in('',0) and len(row)>7: row.pop()
    righe.append(row)
js='// Albo dei premi, generato da aggiornamento/premi/aggiorna.py il '+OGGI.strftime('%d/%m/%Y')+'. P = premi, C = categorie, T = opere con più vittorie, R = vincitori\nconst DATI='+json.dumps(dict(agg=OGGI.isoformat(),P=P,TIPI=TIPI,C=C,T=T,R=righe),ensure_ascii=False,separators=(',',':'))+';\n'
open(OUT,'w').write(js)
print(len(R),'vincitori,',len(P),'premi,',len(T),'opere ripetute')
