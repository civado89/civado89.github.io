from gen import *
IT='it'
S='Premio Strega'
CUR=dict(l=None)
def ex(s): return re.sub(r'\s*[(,]?\s*\b(ex[ -]?aequo|a pari merito)\b\s*(con)?\)?\s*:?\s*',' ',s,flags=re.I).strip(' ,;')
def lk(e,t):
    for a in e.select('a[href]'):
        if one(a) and (one(a) in t or t in one(a)) and len(one(a))>.6*len(t): return link(a.parent) if len(a.parent.select('a'))==1 else link(bs4.BeautifulSoup(str(a),'lxml'))
    return None
ED=r'Mondadori|Einaudi|Rizzoli|Feltrinelli|Laterza|Il Mulino|Editor[ei]|Edizioni|Edizione|Editrice|Adelphi|Garzanti|Bompiani|Marsilio|Guanda|Longanesi|UTET|Utet|Carocci|Press|Sellerio|Neri Pozza|Vallecchi|Rusconi|Cappelli|\bPan\b|Gangemi|Bulzoni|Camunia|Rubbettino|Fazi|Lepisma|Quodlibet|Babalibri|Lapis|Beisler|Donzelli|Aragno|Theoria|Giunti|Salerno|Sansoni|Borla|Newton|Sperling|Piemme|Parallelo|Minimum|minimum'
def atd(e,s):
    """Autore, Titolo (Editore) oppure Autore, Titolo, Editore"""
    s=ex(s.strip(' .;')); ed=''; s=re.sub(r',? (?:19|20)\d\d$','',s); s=re.sub(r', (?:Macerata|Milano|Torino|Roma|Bologna|Firenze|Palermo|Venezia|Napoli|Bari|Padova)$','',s)
    m=re.match(r'^(.*?)\s*\(([^()]{2,60})\)\W*$',s)
    if m and not re.search(r'\d{4}|trad|vincit|premio|sezione',m[2],re.I): s,ed=m[1],m[2]
    it=corsivo(e)
    if it and s.find(one(it[0]))>3:
        k=s.find(one(it[0])); t=s[k:]; au=re.sub(r'(\s*[,:-]|\s+per|\s+con)+\s*$','',s[:k]).strip()
        if not ed:
            q=re.match(r'^(.+?)[,.]\s+([A-Z][\w.&’\' /-]{2,45})$',t)
            if q and (re.search(ED,q[2]) or q[1].strip(' ,.').endswith(one(it[-1]))): t,ed=q[1],q[2]
        return [(re.sub(r'\s*\([^)]*\)','',au),t,ed,lk(e,t))]
    m=re.match(r'^(.*?)(?:\s*,\s+(?:per\s+)?|\s*:\s+|\s+-\s+|\s+per\s+)(.+)$',s)
    if not m: return [('',s,ed,lk(e,s))]
    au,t=m[1],m[2]
    it=corsivo(e); 
    for i in it:
        k=s.find(one(i))
        if k>0:
            au=re.sub(r'(\s*[,:-]|\s+per|\s+con)+\s*$','',s[:k]).strip(); t=s[k:]; break
    if not ed:
        q=re.match(r'^(.+?)[,.]\s+([A-Z][\w.&’\' /-]{2,45})$',t)
        if q and (re.search(ED,q[2]) or it and one(it[0]) and q[1].strip(' ,.').endswith(one(it[-1]))): t,ed=q[1],q[2]
    if not au: return [('',t,ed,lk(e,t))]
    return [(re.sub(r'\s*\([^)]*\)','',au),t,ed,lk(e,t))]
def tda(e,s):
    """Titolo di Autore, Editore"""
    s=ex(s.strip(' .;')); s=re.sub(r'\s*\((?:trad|vincit)[^()]*\)','',s); s=re.sub(r',?\s*(?:[–-]\s*)?(?:ill\.|illustrazioni|illustrato|illustrata|testi?|traduzione|con le ill)[^,]*','',s)
    k=None; it=corsivo(e)
    if it and s.startswith(one(it[0])): k=len(one(it[0]))
    m=re.match(r'^(.+?),?\s+di\s+([A-ZÀÉŠ].+)$',s[k-1:] if k else s) if k else None
    if k and m: t=s[:k]; r_=m[2]
    else:
        # ultimo " di Nome"
        m=re.match(r'^(.+),?\s+di\s+([A-ZÀÉŠ][^,]*(?:,.*)?)$',s)
        if not m:
            q=s.split(', ')
            return [(q[-2],', '.join(q[:-2]),q[-1],lk(e,', '.join(q[:-2])))] if len(q)>2 else [('',s,'',lk(e,s))]
        t,r_=m[1],m[2]
    q=re.split(r',\s+(?=[^,]+$)',r_,maxsplit=1) if ',' in r_ else [r_]
    r2=r_.split(', '); 
    r2=[x for x in r2 if not re.fullmatch(r'\d{4}\.?',x)]
    au=r2[0]; ed=r2[-1] if len(r2)>1 else ''
    if len(r2)>2: au=', '.join(r2[:-1])
    return [(au,t.strip(' ,'),re.sub(r' (editore|editori) .*$','',ed),lk(e,t.strip(' ,')))]
def multi(e,s,sep=r'\s+e(?:\s+ad?)?\s+(?=[A-ZÀ][^,]+, (?:per )?)'):
    out=[]
    for x in re.split(sep,s): out+=atd(e,x)
    return out
T('strega',IT,S,'Premio Strega',ti=[0],cols=dict(y=1,a=3,t=4,e=5))
L('stregagiovani',IT,S,'Premio Strega Giovani',sel='Strega Giovani.*Albo',rx=atd)
L('stregaeuropeo',IT,S,'Premio Strega Europeo',sel='Strega Europeo.*Albo',rx=lambda e,s:atd(e,re.sub(r',? tradott[oa] da.*$','',s)))
def fas(s,H):
    m=re.match(r'^(6\+|8\+|11\+)\s*[-–]\s*(.+)$',s) or re.match(r'^([^:-]{3,40}(?:esordio|illustra|tradu)[^:-]*)\s*[-–:]\s*(.+)$',s,re.I)
    return (('Categoria ' if '+' in m[1] else '')+m[1],m[2]) if m else None
L('stregaragazzi',IT,S,fas,sel='Ragazze e Ragazzi.*Albo',rx=atd,m=lambda c:c.startswith('Categoria'))
PRE=lambda b:(lambda s,H:(b+' '+s.split(' - ')[0],s.split(' - ',1)[1]) if re.match(r'(Giovani|Internazionale) - ',s) else b)
L('stregapoesia',IT,S,PRE('Premio Strega Poesia'),sel='Strega Poesia.*Albo',rx=atd)
L('stregasaggistica',IT,S,PRE('Premio Strega Saggistica'),sel='Strega Saggistica.*Albo',rx=atd)
T('campiello',IT,'Premio Campiello','Premio Campiello',ti=[0])
T('bancarella',IT,'Premio Bancarella','Premio Bancarella',ti=[0])
T('bancarellino',IT,'Premio Bancarellino','Premio Bancarellino',ti=[0],cols=dict(y=1,t=2,a=3,e=4))
T('bancsport',IT,'Premio Bancarella Sport','Premio Bancarella Sport',cols=dict(y=1,t=2,a=3,e=4))
T('brancati',IT,'Premio Brancati',lambda x,H,G:('Premio Brancati-Zafferana' if G(x,'c').t in '-–—' else G(x,'c').t),ti=[0],cols=dict(y=0,c=1,a=2,t=3,e=None,r=None),m=lambda c:c in('Narrativa','Premio Brancati-Zafferana'))
T('premiolettori',IT,'Premio dei Lettori','Premio dei Lettori',ti=[0],cols=dict(y=1,a=2,t=3,e=4),md=-1)
T('chiara',IT,'Premio Chiara','Premio Chiara',ti=[0],cols=dict(y=1,t=2,a=3,e=4))
T('alassio',IT,"Premio Alassio Centolibri - Un autore per l'Europa","Un autore per l'Europa",ti=[0])
def vc(s,H):
    P=lib.PAR
    if P.endswith(':') and len(P)<110:
        c=re.sub(r'\s*\(?ex aequo\)?|[,\s:]+$','',P).strip(' ,:')
        if re.search('minori|medagli|segnalat|menzion|finalist|stagione',c,re.I): return None
        return (c[0].upper()+c[1:],s)
    m=re.match(r'^([A-ZÀa-z][^:]{3,70}?)\s*:\s*(.+)$',s)
    if not m or re.search('minori|medagli|segnalat|menzion',m[1],re.I): return None
    c=re.sub(r'\s*\(?ex aequo\)?|[,\s]+$','',m[1]).strip(' ,'); return (c[0].upper()+c[1:],m[2])
def viar(e,s):
    if e.find_parent('li') and re.match(r'^Narrativa \(ex',one(e)): return []
    return [x for y in s.split(' ; ') for x in atd(e,y)]
VN=re.compile(r'^(Narrativa|Saggistica|Poesia|Romanzo|Premio Viareggio)(, primo premio)?$',re.I)
L('viareggio',IT,'Premio Viareggio',lambda s,H:vc(s,H) if not re.search('^Segnal|^Riconoscimenti spec',s) else None,sel='^Vincitori',m=lambda c:bool(VN.match(c)),rx=viar)
CINE=re.compile(r'cinema|televis|scienz|informaz|giornal|lavoro|teatro|sport|music|comunicaz|econom|person|carriera|arti|moda|impegno|divulg',re.I)
def mon(s,H):
    x=vc(s,H)
    return x if x and not CINE.search(x[0]) else None
L('mondello',IT,'Premio Mondello',mon,sel='Vincitori',m=lambda c:bool(re.match(r'^(autore (italiano|straniero)|opera italiana|narrativa straniera|letteratura$|premio mondello|autor[ei] italian|opera di autore)',c,re.I)),rx=lambda e,s:[z for y in re.split(r'; |(?<=\)),\s+(?=[A-ZÀ])',s) for z in atd(e,y)])
def grin(e,s):
    b=e.find(['b','strong']); it=corsivo(e)
    if '*' in s: au,t=s.split('*',1); n='vincitore assoluto (Supergrinzane)'
    else:
        n=''
        if it: k=s.find(one(it[0])); au,t=s[:k],s[k:]
        else: return []
    return [(au.strip(' ,'),t.strip(' ,'),'',lk(e,t.strip()),n)]
L('grinzane',IT,'Premio Grinzane Cavour',lambda s,H:H[-1] if H[-1] in('Narrativa Italiana','Narrativa Straniera') else None,rx=grin)
L('scerbanenco',IT,'Premio Scerbanenco','Premio Scerbanenco',sel="Albo",rx=atd)
def ura(e,s):
    s=re.sub(r'^\d+ª edizione\s*:\s*','',s); n=''
    s=re.sub(r',?\s*pubblicato come.*$|\s*\((?:pubbl|Urania|Millemondi)[^()]*(?:\([^()]*\))?[^()]*\)?.*$','',s)
    return [y for x in re.split(r'; | ex aequo ',s) for y in atd(e,x)]
L('urania',IT,'Premio Urania','Premio Urania',sel='Vincitori',rx=ura,skip='^Quegli anni',yrx=r'^\W*((?:19|20)\d\d)\s*[-–:]\s*')
def nap(e,s):
    out=[]
    y=re.match(r'\W*20(1[7-9]|2)',lib.PAR0)
    if y: return atd(e,s)
    for x in re.split(r'\)\s+e\s+',ex(s)):
        m=re.match(r'^(.+), ([^,(]+?)\s*(?:\(([^()]+)\)?)?\W*$',x)
        if m: out.append((m[2],m[1],m[3] or '',lk(e,m[1])))
    return out
L('napoli',IT,'Premio Napoli',lambda s,H:(lambda m:(m[1].capitalize() if m[1]!='narrativa' else 'Narrativa italiana',s[:m.start()]) if m else 'Narrativa italiana')(re.search(r'\s*\((narrativa|poesia|saggistica|graphic novel|romanzo|saggio)[^)]*\)\W*$',s)),sel='narrativa italiana',rx=nap)
L('rezzori',IT,'Premio Gregor von Rezzori','Miglior romanzo straniero',sel='romanzo straniero',rx=lambda e,s:[(q[0],re.sub(r'\s*\([^()]*\)$','',q[1]),'',lk(e,q[1])) for q in [re.split(r'\s+-\s+',s,maxsplit=1)] if len(q)>1])
L('vittorini',IT,'Premio Vittorini','Premio Vittorini',sel='Albo',rx=lambda e,s:[] if re.search('^(Super)?premio|^Riconosc|^Menz',s,re.I) else atd(e,s))
L('pavese',IT,'Premio Cesare Pavese','Premio Pavese',sel='Vincitori',rx=atd)
T('morante',IT,'Premio Procida-Isola di Arturo-Elsa Morante',None,cols=dict(y=1,a=2,t=3,e=4,c=5),m=lambda c:c=='Narrativa')
L('estense',IT,'Premio Estense',lambda s,H:'Riconoscimento Gianni Granzotto' if re.search('riconoscimento',H[-1]) else 'Premio Estense',m=lambda c:c=='Premio Estense',sel='Vincitori',rx=lambda e,s:multi(e,s.replace(', per ',', ')))
def acq(e,s):
    s=re.sub(r'\s*\((?:ex aequo)\)','',s); return atd(e,s)
def acc(s,H):
    if s.startswith('Sezione') or re.match(r'^(Premio|Opera|Romanzo|Testimone|Menzione|La storia|Storia in)[^:]{0,60}:',s):
        c,x=s.split(':',1); c=re.sub(r'^Sezione\s+','',c).strip(); return (c[0].upper()+c[1:],x.strip()) if not re.search('Testimone|Medaglia|Menzion|speciale|carriera',c) else None
    return ('Premio Acqui Storia',s) if re.search('Albo',H[-1]) else None
L('acqui',IT,'Premio Acqui Storia',acc,sel='vincitori',rx=lambda e,s:[z for y in re.split(r'(?<=[a-zò])\s*;\s+(?=[A-Z])|(?<=Adelphi) e |(?<=Mondadori) e ',s) for z in acq(e,y)],el=('li','dd'),y1=2018,m=lambda c:bool(re.match('Premio Acqui|Scientific|Divulg|Romanzo st|Storico',c)))
def poz(e,s): return atd(e,re.sub(r'\s*\([^()]*(?:premio|vincit|segnal|sezione)[^()]*\)','',s))
L('pozzale',IT,'Premio Pozzale Luigi Russo',lambda s,H:None if re.search('secondo premio|terzo premio|segnalat|menzion|quarto premio',s) else 'Premio Pozzale Luigi Russo',sel='premiati',rx=poz)
L('tedeschi',IT,'Premio Tedeschi','Premio Tedeschi',rx=atd,sel='(?i)albo|vincit')
def asi(x,G): return ''
T('asimov',IT,'Premio Asimov','Premio Asimov')
T('calvino',IT,'Premio Italo Calvino','Miglior inedito')
L('fiesole',IT,'Premio Fiesole Narrativa Under 40','Premio Fiesole Under 40',rx=atd)
T('bergamo',IT,'Premio Bergamo (letteratura)','Premio Bergamo')
T('bridge',IT,'Premio letterario The Bridge',None,cols=dict(y=1,a=2,t=3,e=4,c=5,r=None))
T('cortina',IT,"Premio Cortina d'Ampezzo",'Premio Cortina',ti=[0]); T('cortina',IT,"Premio Cortina d'Ampezzo",'Premio della Montagna',ti=[1],m=False)
T('berto',IT,'Premio Giuseppe Berto','Opera prima')
T('fante',IT,'Premio John Fante Opera Prima','Opera prima')
T('dessi',IT,'Premio Dessì','Poesia',cols=dict(y=0,t=1,a=None)); T('dessi',IT,'Premio Dessì','Narrativa',cols=dict(y=0,t=2,a=None))
def fen(e,s):
    s=re.sub(r'^[^:,]{3,40}:\s*','',s); m=re.match(r'^(.+?),\s*(.+?)\s*[–-]\s*([^–-]+)$',s); return [(m[1],m[2],m[3],lk(e,m[2]))] if m else atd(e,s)
L('fenice',IT,'Fenice-Europa','Premio Fenice-Europa',sel='Albo',rx=fen,skip='superv')
L('galileo',IT,'Premio letterario Galileo per la divulgazione scientifica','Premio Galileo',sel='^Vincitori',yrx=r'^\d+ª edizione,?\s*(\d{4})\s*:\s*',rx=lambda e,s:tda(e,re.sub(r',\s*di ',' di ',s)))
L('dea',IT,'Premio DeA Planeta','Premio DeA Planeta',sel='Vincitori',rx=lambda e,s:tda(e,s) if e.find(['b','strong']) else [])
L('basilicata',IT,'Premio letterario Basilicata',lambda s,H:H[-1],sel='Albo',rx=atd,m=lambda c:'narrativa' in c)
L('boccaccio',IT,'Premio letterario Boccaccio',lambda s,H:H[-1].replace('Sezione ',''),sel='Albo',z=True,yrx=r'^((?:19|20)\d\d)\W+')
T('rigoni',IT,'Premio Mario Rigoni Stern','Premio Rigoni Stern',ti=[0])
L('bagutta',IT,'Premio Bagutta','Premio Bagutta',sel='Vincitori del Premio Bagutta per',rx=atd)
L('bagutta',IT,'Premio Bagutta','Opera prima',sel='opera prima',rx=atd,m=False)
L('malaparte',IT,'Premio Malaparte','Premio Malaparte',sel='Vincitori',z=True)
def com(s,H):
    x=vc(s,H); return x if x else None
L('comisso',IT,'Premio Comisso',lambda s,H:com(s,H) if not re.search('carriera',s) else None,sel='premiate',rx=tda,m=lambda c:c in('Narrativa','Biografia'))
def andc(s,H):
    m=re.match(r'^(Miglior[^:–-]*?|Superpremio[^:]*?|Super Premio[^:]*?|Premio speciale[^:–-]*?|Premio STRADE[^:]*?)\s*(?::|\s[–-])\s*(.+)$',s)
    if not m or re.search('collana|progetto|scritt|illustrat|autore|autrice|editor|digital|creazione|traduttore|miglior artista',m[1],re.I): return None
    c=re.sub(r'\bda 0 a 6\b|0-6','0/6',m[1]).replace('gli ','gli '); return (re.sub(r'\s+',' ',c),m[2])
L('andersen',IT,'Premio Andersen',andc,sel='vincitori',rx=tda,m=lambda c:bool(re.match(r'Miglior libro .*anni',c)))
def andp(s,H):
    m=re.match(r'^(Miglior (?:scrittor\w+|illustrator\w+|illustratric\w+|autor\w+)[^:–-]*?)\s*(?::|\s[–-])\s*(.+)$',s); return (m[1],m[2]) if m else None
L('andersen',IT,'Premio Andersen',andp,sel='vincitori',z=True,m=False)

# altri premi italiani
def fla(e,s):
    s=re.sub(r'\s*\((?:Super|saggistica|elzeviro|narrativa|opera|premio)[^)]*\)','',s); return tda(e,s)
L('flaiano',IT,'Premio Flaiano per la narrativa','Premio Flaiano di narrativa',sel='Albo',rx=fla)
def str_(e,s):
    m=re.match(r'^(.+?) di (.+?)\s*[-–]\s*(.+)$',s); return [(m[2],m[1],m[3],lk(e,m[1]))] if m else tda(e,s)
L('stresa',IT,'Premio Stresa di Narrativa','Premio Stresa',sel='Albo',rx=str_)
L('racalmare',IT,'Premio letterario Racalmare Leonardo Sciascia','Premio Racalmare',sel='Vincitori',rx=atd,skip='carriera|speciale')
L('rhegium',IT,'Premio Nazionale Rhegium Julii',vc,sel='Albo',rx=lambda e,s:[z for y in s.split('; ') for z in atd(e,y)],m=lambda c:bool(re.match('Narrativa$|Poesia$|Saggistica$',c)))
togli(lambda r:re.fullmatch('Narrativa|Saggistica|Poesia|Opera prima[a-z ]*|Prem[io]+[^:]*',r['t']) and not r['au'] or re.search('non assegnato',r['t'],re.I) or r['c'] in('Premio non assegnato','Segnalazioni speciali','Segnalazioni','Segnalazione di merito','Settima Arte','Nona Arte','Musica - Il suono delle parole','Giornalismo') and r['p'] not in('boccaccio',) or 'Tesi di laurea' in r['c'] or re.search('N\\.B|per gli articoli',r['t']+r['au']))
for r in lib.R:
    if r['c']=='?': r['c']='Premio speciale'
D=dict
mano('andersen',2022,'Il mondo a',D(t='Il mondo a...',ed='Babalibri'))
mano('andersen',2022,'Mule Boy',D(t='Mule Boy e il Troll dal cuore strappato',au='Øyvind Torseter',ed='Beisler'))
mano('andersen',2016,'Joris Chamblain',D(t='I diari di Cerise. 1. Lo zoo di pietra',au='Joris Chamblain, Aurélie Neyret'))
mano('andersen',2013,'Quindici giorni senza',D(t='Quindici giorni senza testa',au='Dave Cousins',ed='San Paolo'))
mano('estense',2002,'mare di sabbia',D(t='Il grande mare di sabbia',au='Stefano Malatesta'))
mano('racalmare',2019,'Da un altro mondo',D(t='Da un altro mondo',au='Evelina Santangelo',ed='Einaudi'),D(t='Sabbia nera',au='Cristina Cassar Scalia',ed='Einaudi'))
mano('napoli',2024,'Cinema di sortilegi',D(t='Cinema di sortilegi',au='Tommaso Ottonieri',ed='La vita felice'),D(t='I Tolki',au='Ida Travi',ed='Il Saggiatore'))
mano('napoli',2025,'Antigone nella',D(t='Antigone nella città dei pazzi',au='Luigi Trucillo',ed='Cronopio'),D(t='Serie nera e verde',au='Giusi Drago',ed='Seri'))
mano('galileo',2026,'Massarelli',D(t="La coda dell'oppio"[:0] or '@',au='Stefano Massarelli'))
mano('mondello',1983,'Pietre nere',D(t='Pietre nere',au='Ignazio Buttitta',ed='Feltrinelli'))
mano('mondello',1981,'dodici abati',D(t='I dodici abati di Challant',au='Laura Mancinelli',ed='Einaudi'))
mano('brancati',1985,'Frazzetto',D(t='Giuseppe Frazzetto',au='',z=1),D(t='Luisa Paladino',au='',z=1))
mano('brancati',1992,'Istituto Stet',D(t='José Saramago',au='',z=1)); mano('brancati',1993,'Istituto Luce',D(t='Barry Gifford',au='',z=1)); mano('brancati',1994,'Istituto dell',D(t='Aleksandr Solženicyn',au='',z=1),D(t='Jorge Amado',au='',z=1))
for r in lib.R:
    if r['p']=='brancati' and r['t']==r['au']: r['z']=1; r['au']=''
    if r['p']=='dessi' and not r['au'] and ', ' in r['t']: r['au'],r['t']=r['t'].split(', ',1)
    if r['p']=='asimov':
        m=re.match(r'^(.+) \(([^()]+)\)$',r['t'])
        if m: r['t'],r['ed']=m[1],m[2]
    if r['p']=='boccaccio': r['m']=int(r['c'] in('Narrativa','Internazionale'))
persone('dessi','napoli','racalmare')
persone('mondello','comisso','pavese','estense','viareggio','morante','basilicata','andersen','brancati','rhegium')
if __name__=='__main__': fine('r_li1.json')
