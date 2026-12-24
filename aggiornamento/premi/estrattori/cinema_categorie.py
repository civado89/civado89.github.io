# nomi italiani delle categorie, a partire da quelli delle pagine
import re
R=[l.split(' => ') for l in r'''
^(best )?british independent film$ => Miglior film
(^|best )actor in a motion picture – drama|^actor – motion picture drama => Migliore attore in un film drammatico
actress in a motion picture – drama|actress – motion picture drama => Migliore attrice in un film drammatico
^actor in a motion picture – musical|^actor – motion picture (musical|comedy) => Migliore attore in un film commedia o musicale
actress in a motion picture – musical|actress – motion picture (musical|comedy) => Migliore attrice in un film commedia o musicale
^supporting actor – motion picture => Migliore attore non protagonista
female actor in a supporting => Migliore attrice non protagonista
female actor in a leading|^female lead$ => Migliore attrice
children|family film => Miglior film per ragazzi
performance in a comic role|comedic performance => Migliore interpretazione comica
performance in a negative role => Miglior cattivo
^actor (– motion picture|in a motion picture|of the year)$|lead actor – film|main actor in a film => Migliore attore
^actress (– motion picture|in a motion picture|of the year)$|lead actress – film|main actress in a film => Migliore attrice
international actor|world actor => Migliore attore internazionale
international actress => Migliore attrice internazionale
^male debut => Migliore attore esordiente
^female debut => Migliore attrice esordiente
stunt ensemble => Migliori controfigure
soundtrack => Migliore colonna sonora
directing award documentary|direction in a documentary => Migliore regia di documentario
directing award dramatic => Migliore regia, film di finzione
cinematography in a documentary => Migliore fotografia di documentario
audience award documentary => Premio del pubblico, documentari
audience award dramatic => Premio del pubblico, film di finzione
young audience => Premio del pubblico giovane
gotham independent film audience|audience => Premio del pubblico
female playback => Migliore cantante di playback, donne
male playback => Migliore cantante di playback, uomini
top ten films => I dieci film dell'anno
top ten independent => I dieci film indipendenti dell'anno
top five documentary => I cinque documentari dell'anno
top five international => I cinque film stranieri dell'anno
debut screenwriter => Migliore sceneggiatura d'esordio
screenwriter of the year|^screenplay, original => Migliore sceneggiatura
british or irish film => Miglior film britannico
british performer => Migliore interprete britannico
ibero-american comedy => Migliore commedia iberoamericana
lead performance in a comedy => Migliore interpretazione in una commedia
lead performance in a drama => Migliore interpretazione in un film drammatico
supporting performance in a comedy => Migliore interpretazione non protagonista in una commedia
supporting performance in a drama => Migliore interpretazione non protagonista in un film drammatico
drama film => Miglior film drammatico
box office => Successo al botteghino
juvenile => Oscar giovanile
production supervision => Migliore direzione di produzione
world cinema => Contributo europeo al cinema mondiale
university => Premio degli studenti universitari
culture prize => Premio della cultura
^nastro.*screenplay => Migliore sceneggiatura
action sequence|^action$ => Migliore scena d'azione
dance sequence => Miglior ballo
scared-as => Migliore interpretazione di terrore
on-screen duo => Miglior coppia
most desirable male => Uomo più desiderabile
most desirable female => Donna più desiderabile
cameo => Miglior cameo
dressed => Miglior look
virtual performance => Migliore interpretazione virtuale
sexiest => Interpretazione più sexy
haven't seen => Film dell'estate ancora da vedere
summer movie so far => Film dell'estate
jaw dropping => Momento più sbalorditivo
shirtless => Migliore interpretazione a torso nudo
transformation => Migliore trasformazione
action performance => Migliore interpretazione d'azione
superstar => Superstar mondiale
gut-wrenching => Interpretazione più straziante
musical moment => Miglior momento musicale
scene of the year => Scena dell'anno
art of 3d => Miglior uso del 3D
voice acting => Miglior doppiaggio
character animation in a feature => Migliore animazione dei personaggi
character animation in a live => Migliore animazione dei personaggi in un film dal vivo
character design => Miglior disegno dei personaggi
achievement for directing in a feature|^directing in a feature => Migliore regia
writing in a feature => Migliore sceneggiatura
home entertainment => Miglior film per l'home video
long featurette|featurette => Miglior mediometraggio
unique contribution => Premio alla carriera
opera film => Miglior film d'opera cinese
taiwanese filmmaker => Cineasta taiwanese dell'anno
popular film => Miglior film popolare
second best => Secondo miglior film
bengali => Miglior film in bengalese
hindi => Miglior film in hindi
kannada => Miglior film in kannada
malayalam => Miglior film in malayalam
marathi => Miglior film in marathi
tamil => Miglior film in tamil
telugu => Miglior film in telugu
indie film => Miglior film indipendente
animated or mixed => Miglior film d'animazione
cast – motion => Miglior cast
best one => Miglior film straniero
young actor => Miglior giovane interprete
cis and baltic => Miglior film della CSI e del Baltico
education values|values education => Premio cinema ed educazione ai valori
trailer => Miglior trailer
^effects$ => Migliori effetti visivi
douglas hickox => Miglior regista esordiente
raindance maverick => Miglior film a basso budget
richard harris => Premio alla carriera
robert altman => Premio Robert Altman (cast e regia)
john cassavetes => Premio John Cassavetes (film a basso costo)
milestone|visionary|stanley kramer => Premio speciale
^(motion |theatrical motion )?picture$|^(best )?(feature )?film$|^movie$|^movie of the year$|^picture of the year$|^film of the year$|^award for best film$|^grand prize – film$|^feature$|^theatrical motion picture$ => Miglior film
motion picture – drama$ => Miglior film drammatico
motion picture – musical or comedy$ => Miglior film commedia o musicale
\bactor in a motion picture – drama|actor – motion picture drama => Migliore attore in un film drammatico
actress in a motion picture – drama|actress – motion picture drama => Migliore attrice in un film drammatico
\bactor in a motion picture – musical|actor – motion picture musical|actor – motion picture comedy => Migliore attore in un film commedia o musicale
actress in a motion picture – musical|actress – motion picture musical|actress – motion picture comedy => Migliore attrice in un film commedia o musicale
non-english language$|not in the english language$|^non-english language film$|foreign[ -]language (motion picture|film)|^foreign film$|award for best foreign film|international (feature )?film$|^international feature$ => Miglior film straniero
english-language foreign film|^english language film => Miglior film straniero in lingua inglese
non-european film => Miglior film non europeo
european film$ => Miglior film europeo
from the european union => Miglior film dell'Unione europea
ibero-american => Miglior film iberoamericano
asian chinese language => Miglior film asiatico in lingua cinese
mainland and taiwan => Miglior film di Cina e Taiwan
asian film => Miglior film asiatico
co-?produ|european co-producer => Miglior coproduzione
supporting (actor|male)|(male )?actor in a supporting|best supporting actor => Migliore attore non protagonista
supporting (actress|female)|(female actor|actress) in a supporting => Migliore attrice non protagonista
supporting performance|supporting role$ => Migliore interpretazione non protagonista
worst supporting actor => Peggior attore non protagonista
worst supporting actress => Peggiore attrice non protagonista
worst actor => Peggior attore
worst actress => Peggiore attrice
worst picture => Peggior film
worst director => Peggior regista
worst screenplay => Peggiore sceneggiatura
worst original song => Peggiore canzone
worst new star => Peggior esordiente
worst musical score => Peggiore colonna sonora
worst screen combo => Peggiore coppia
worst remake => Peggior remake, scopiazzatura o seguito
actor in an action movie => Migliore attore in un film d'azione
actress in an action movie => Migliore attrice in un film d'azione
actor in a comedy => Migliore attore in una commedia
actress in a comedy => Migliore attrice in una commedia
action choreography => Migliore coreografia d'azione
animated short|short animation|animated short subject|short animated => Miglior cortometraggio d'animazione
documentary short|short documentary => Miglior cortometraggio documentario
(live action|fiction|fictional) short => Miglior cortometraggio di finzione
canadian short film => Miglior cortometraggio canadese
international short film => Miglior cortometraggio internazionale
british short film => Miglior cortometraggio britannico
short film|^short => Miglior cortometraggio
feature — independent|feature – independent => Miglior film d'animazione indipendente
documentary screenplay => Migliore sceneggiatura di documentario
directing – documentar|directorial achievement in documentary => Migliore regia di documentario
first-time => Migliore regia esordiente
directing – feature|directorial achievement in theatrical => Migliore regia
animat(ed|ion)( feature| motion picture)?( film)?$|^animation( film)?$|animation of the year|^animated film|^best animated => Miglior film d'animazione
documentary|non-fiction => Miglior documentario
new director|new director|directorial debut|breakthrough director|new filmmaker|debut film of a director|debut director|best new director => Miglior regista esordiente
first canadian|canadian first => Miglior opera prima canadese
first (feature )?(film|feature)$|debut feature|first feature film => Miglior opera prima
debut by a british => Miglior esordio britannico
first screenplay => Migliore sceneggiatura d'esordio
adapted screenplay|screenplay \(adapted\)|based on material|^adaptation$ => Migliore sceneggiatura non originale
original screenplay or adaptation => Migliore sceneggiatura
original screenplay|written directly|screenplay \(original\) => Migliore sceneggiatura originale
british screenplay => Migliore sceneggiatura britannica
^(screenplay|script|writing|screenwriter|screenplay of the year|best screenplay|screenplay – film|award for best screenplay)$ => Migliore sceneggiatura
written musical => Migliore sceneggiatura di musical
written western => Migliore sceneggiatura di western
written film concerning => Migliore sceneggiatura sulla vita americana
written drama => Migliore sceneggiatura drammatica
written comedy => Migliore sceneggiatura di commedia
^story$|original story => Miglior soggetto
dialogue => Migliori dialoghi
british director => Miglior regista britannico
foreign director => Miglior regista straniero
foreign actor => Migliore attore straniero
foreign actress => Migliore attrice straniera
british actor => Migliore attore britannico
british actress => Migliore attrice britannica
performance by an actor in a british => Migliore attore
performance by an actress in a british => Migliore attrice
^(silver bear for best |silver shell for best |award for best )?(director|direction)$|^director of the year$|^director – film$|^directing$ => Migliore regia
most popular actor => Attore più amato
most popular actress => Attrice più amata
most popular film => Film più popolare
^(new actor|male newcomer|most promising actor|male revelation|new actor – film|new male)|new star of the year – actor => Migliore attore esordiente
^(new actress|female newcomer|most promising actress|female revelation|new actress – film)|new star of the year – actress => Migliore attrice esordiente
newcomer|new performer|breakthrough perf|breakthrough => Migliore esordiente
young (actor or actress|performer)|younger actor => Miglior giovane interprete
child artist => Miglior interprete bambino
^(performance by )?(an? )?(outstanding performance by )?(an )?(male )?actor( in a leading role| in leading role| in a movie|– film| – film)?$|leading actor|male lead|performance by a male actor in a leading|performance by an actor in a leading|for best actor$|award for best actor in leading|^actor in a leading role => Migliore attore
^(performance by )?(an? )?actress( in a leading role| in leading role| in a movie| – film)?$|leading actress|female lead|performance by a female actor in a leading|performance by an actress in a leading|for best actress$|actress in leading => Migliore attrice
lead(ing)? performance|leading role$|^performance$ => Migliore interpretazione
cast in a motion picture|ensemble|^cast$|casting and ensemble => Miglior cast
stunt ensemble|stunt => Migliori controfigure
casting => Miglior casting
cinematograph => Migliore fotografia
film editing|^editing$|^editor$|editorial => Miglior montaggio
sound editing => Miglior montaggio sonoro
sound => Miglior sonoro
visual effects|special effects|animated effects => Migliori effetti visivi
make-?up & costume|costume make ?up|costume and make => Migliori costumi e trucco
costume => Migliori costumi
hairstyl(ing|es)$|make-?up and hair => Miglior trucco e acconciatura
^hair => Migliori acconciature
make-?up => Miglior trucco
production design|art direction|stage design|set design|art director => Migliore scenografia
original (film )?song|^song|song from a movie => Migliore canzone
choreography|dance direction => Migliore coreografia
male playback => Migliore cantante di playback
female playback => Migliore cantante di playback (femminile)
lyrics|lyricist => Migliori testi delle canzoni
background score => Migliore colonna sonora
score|music|composer|soundtrack => Migliore colonna sonora
producer$|^production$ => Miglior produttore
assistant director => Miglior aiuto regista
horror film|^horror$ => Miglior film horror
science fiction film => Miglior film di fantascienza
sci-?fi/horror => Miglior film di fantascienza o horror
sci-?fi/fantasy => Miglior film di fantascienza o fantasy
fantasy film => Miglior film fantasy
action movie|action or adventure|action film => Miglior film d'azione
thriller => Miglior thriller
comic-to-film => Miglior film da fumetto
independent film => Miglior film indipendente
british film => Miglior film britannico
danish film => Miglior film danese
canadian film => Miglior film canadese
flemish film => Miglior film fiammingo
french-language => Miglior film in francese
fiction film|narrative feature => Miglior film di finzione
non-american film => Miglior film non americano
american film => Miglior film americano
children => Miglior film per ragazzi
^comedy|comedy film => Migliore commedia
^musical => Miglior musical
^drama(tic)?$ => Miglior film drammatico
poster => Miglior manifesto
lifetime|life achievement|honorary|cecil b|career|leopard of honour|donostia|akira => Premio alla carriera
audience|people's choice|popular choice|fan favou?rite|public => Premio del pubblico
special award|special achievement|special mention|special jury award => Premio speciale
ecumenical => Premio della giuria ecumenica
fipresci|international critics|critics' prize => Premio della critica internazionale
queer|teddy|sebastiane => Premio LGBT
grand jury prize documentary => Gran premio della giuria, documentari
grand jury prize dramatic => Gran premio della giuria, film di finzione
grand jury => Gran premio della giuria
jury prize => Premio della giuria
discovery => Rivelazione dell'anno
^kiss => Miglior bacio
^fight => Miglior combattimento
villain => Miglior cattivo
^hero => Miglior eroe
technical => Premio tecnico
direct(or|ion|ing)$|director of the year => Migliore regia
'''.strip().split('\n')]
R=[(re.compile(a.strip(),re.I),b) for a,b in R]
def cat(t,pre=''):
    s=re.sub(r'\s*\([^)]*\)$','',t)
    if pre: s=re.sub(pre,'',s,flags=re.I)
    s=re.sub(r"^.*?\b(Awards?|Prize|Donatello|d'Argento|Calf|Lion|Horse|IIFA|Filmfare)( for| –| -|:)?( the)? (?=\w)",'',s) if re.search(r"\b(Awards?|Prize|Donatello|Calf|Lion|Horse) (for|–)",s) else s
    s=re.sub(r"^((for|the|best|outstanding|award|achievement|in|excellence) )+",'',s,flags=re.I)
    if s.lower().startswith('worst'): R2=[x for x in R if 'worst' in x[0].pattern]
    else: R2=R
    for a,b in R2:
        if a.search(s): return b,s
    return None,s

TV=re.compile(r'\bTV\b|televis|series|serie\b|fernseh|streaming|video|album|teatr|theat|música|radio|sit-?com|musik|bühne|book|libro|web|commercial|decade|doku-?soap|show|moderat',re.I)
def en(t):
    if TV.search(t) and not re.search('cinema|film',t,re.I): return None
    return cat(t)[0]
DE=[(r'^(bester )?film international$|bester internationaler film|^bester film international','Miglior film internazionale'),(r'regisseur international','Migliore regia internazionale'),(r'darstellerin international','Migliore attrice internazionale'),(r'darsteller international','Migliore attore internazionale'),
    (r'bester deutscher regisseur|regisseur national','Migliore regia tedesca'),(r'beste deutsche darstellerin|darstellerin national','Migliore attrice tedesca'),(r'bester deutscher darsteller|darsteller national','Migliore attore tedesco'),(r'bester deutscher film|film national|^bester nationaler film','Miglior film tedesco')]
def jupiter(t):
    if TV.search(t) or re.search('netflix|blu',t,re.I): return None
    for a,b in DE:
        if re.search(a,t,re.I): return (b,int(b in('Miglior film internazionale','Miglior film tedesco')),None)
BAY=[(r'^produzent|produktion|produzentenpreis',"Miglior produttore"),(r'nachwuchsproduz','Miglior produttore esordiente'),(r'nachwuchsregie|regie.*nachwuchs','Miglior regista esordiente'),(r'nachwuchsdarstellerin|darstellerin nachwuchs','Migliore attrice esordiente'),(r'nachwuchsdarsteller|darsteller nachwuchs|nachwuchsschausp','Migliore attore esordiente'),(r'dokumentar','Miglior documentario'),(r'kinderfilm|jugendfilm|familienfilm','Miglior film per ragazzi'),(r'animation','Miglior film d\'animazione'),
     (r'^regie|beste regie','Migliore regia'),(r'drehbuch','Migliore sceneggiatura'),(r'darstellerin|schauspielerin','Migliore attrice'),(r'bester (haupt)?(darsteller|schauspieler)|hauptdarsteller$','Migliore attore'),(r'darsteller|schauspieler','Migliore interpretazione'),(r'bildgestalt|kamera','Migliore fotografia'),(r'filmmusik|musik','Migliore colonna sonora'),(r'schnitt','Miglior montaggio'),(r'ehrenpreis','Premio alla carriera'),(r'publikum','Premio del pubblico'),(r'spielfilm|bester film','Miglior film')]
def bavarese(t):
    if re.search('fernseh|TV',t): return None
    for a,b in BAY:
        if re.search(a,t,re.I): return b
ES=[(r'mejor pel[ií]cula (del a|española|cinemat|$)|^mejor (largometraje|pel[ií]cula)','Miglior film'),(r'pel[ií]cula extranjera|pel[ií]cula latino|largometraje latino','Miglior film straniero'),(r'director|direcci[oó]n$','Migliore regia'),(r'actriz','Migliore attrice'),(r'actor','Migliore attore'),(r'animaci','Miglior film d\'animazione'),(r'documental','Miglior documentario'),(r'corto','Miglior cortometraggio'),(r'gui[oó]n','Migliore sceneggiatura')]
def es(t):
    if re.search('serie|televisi|teatr|tv|carteler|música',t,re.I): return None
    for a,b in ES:
        if re.search(a,t,re.I): return b
FR=[(r"valois (de diamant|d'or)|meilleur film$",'Miglior film'),(r'mise en sc[eè]ne|r[ée]alisat','Migliore regia'),(r"actrice",'Migliore attrice'),(r"acteur",'Migliore attore'),(r'sc[ée]nario','Migliore sceneggiatura'),(r'musique','Migliore colonna sonora'),(r'public','Premio del pubblico'),(r'[ée]tudiants','Premio degli studenti'),(r'jury','Premio della giuria'),(r'premier film','Miglior opera prima'),(r'documentaire','Miglior documentario'),(r'court','Miglior cortometraggio')]
def fr(t):
    for a,b in FR:
        if re.search(a,t,re.I): return b

def sxsw(t):
    if re.search('episod|TV|music video|title design|poster|virtual|XR|texas high|excellence',t,re.I): return None
    pub='audience' in t.lower(); d='Doc' in t; sh='short' in t.lower()
    if pub: return ('Premio del pubblico, '+('documentari' if d else 'film narrativi'),0,None) if re.search('feature|competition',t,re.I) and not sh else ('Premio del pubblico, altre sezioni',0,None)
    if re.search('special jury|recognition|honorable',t,re.I): return None
    if re.search('grand jury|competition (winner|jury)|jury award|competition$',t,re.I): return (('Gran premio, cortometraggi' if sh else 'Gran premio, documentari' if d else 'Gran premio, film narrativi'),int(not sh and not d),None) if re.search('narrative|doc',t,re.I) else None
def tribeca(t):
    if re.search('special|mention|episod|online|storyscape|student|podcast|game|immersive|screenplay|cinematograph|editing',t,re.I): return None
    for a,b,m in (('audience.*(doc)','Premio del pubblico, documentari',0),('audience|heineken','Premio del pubblico, film narrativi',0),('founders','Miglior film americano (Founders Award)',1),('international narrative','Miglior film internazionale',0),('world narrative|best narrative feature','Miglior film',1),('(world )?documentary feature|best documentary','Miglior documentario',0),('nora ephron','Premio Nora Ephron',0),('actress','Migliore attrice',0),('actor|performance','Migliore interpretazione',0),('new narrative director','Miglior regista esordiente',0)):
        if re.search(a,t,re.I) and 'short' not in t.lower(): return (b,m,None)
def rembrandt(t):
    if re.search('TV|DVD|song|serie|cinema|book',t,re.I): return None
    for a,b in (('foreign film|international film','Miglior film straniero (voto del pubblico)'),('dutch film','Miglior film olandese (voto del pubblico)'),('foreign actor|international actor','Migliore attore internazionale (voto del pubblico)'),('foreign actress|international actress','Migliore attrice internazionale (voto del pubblico)'),('dutch actress','Migliore attrice olandese (voto del pubblico)'),('dutch actor','Migliore attore olandese (voto del pubblico)')):
        if re.search(a,t,re.I): return (b,int('film' in b and 'Miglior film' in b),None)
