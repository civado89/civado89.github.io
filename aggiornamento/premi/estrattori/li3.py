from gen import *
from li2 import hc
import lib; lib.R=[]; import gen; gen.lib.R=lib.R; LOG.clear()
E_='en'
ANNI=lambda s:re.sub(r'\s*\([^()]*\d{4}[^()]*\)','',s)
# --- persone (carriera)
T('nobel',E_,'List of Nobel laureates in Literature','Premio Nobel per la letteratura',ti=[0],cols=dict(a=2),z=True,win='all')
T('jerusalem',E_,'Jerusalem Prize','Premio Gerusalemme',z=True,win='all',cols=dict(a=2))
T('neustadt',E_,'Neustadt International Prize for Literature','Premio Neustadt',ti=[0],z=True,cols=dict(a=1),win='col')
T('kafka',E_,'Franz Kafka Prize','Premio Franz Kafka',z=True,cols=dict(a=2),win='all')
T('hca',E_,'Hans Christian Andersen Award','Scrittori',ti=[0],z=True,cols=dict(a=1,r=3)); T('hca',E_,'Hans Christian Andersen Award','Illustratori',ti=[1],z=True,cols=dict(a=1,r=3))
T('alma',E_,'Astrid Lindgren Memorial Award','Astrid Lindgren Memorial Award',z=True,win='all')
T('penmalamud',E_,'PEN/Malamud Award','PEN/Malamud Award',z=True,win='all')
T('pennabokov',E_,'PEN/Nabokov Award','PEN/Nabokov Award',z=True,win='all')
T('cervantes','es','Premio Miguel de Cervantes','Premio Cervantes',ti=[0],z=True,cols=dict(a=1),win='all')
T('asturias','es','Premio Princesa de Asturias de las Letras','Premio Princesa de Asturias de las Letras',ti=range(5),z=True,cols=dict(a=1),win='all')
T('buchner','de','Georg-Büchner-Preis','Georg-Büchner-Preis',ti=[0],z=True,cols=dict(a=1),win='all')
T('friedenspreis','de','Friedenspreis des Deutschen Buchhandels','Friedenspreis',z=True,cols=dict(a=1),win='all')
T('camoes','pt','Prémio Camões','Prémio Camões',ti=[1],z=True,cols=dict(a=2),win='all')
# --- mondo inglese fuori da USA e Regno Unito
T('giller',E_,'Giller Prize','Giller Prize',win='res'); T('ggfiction',E_,"Governor General's Award for English-language fiction",'Narrativa',win='col')
T('ggfiction',E_,"Governor General's Award for English-language non-fiction",'Saggistica',win='col')
T('franklin',E_,'Miles Franklin Award','Miles Franklin Award',sel='^Winners'); T('stella',E_,'Stella Prize','Stella Prize',win='res')
COMB('pmla',E_,"Prime Minister's Literary Awards",{1:'Narrativa',2:'Saggistica',3:'Narrativa per giovani adulti',4:'Narrativa per bambini',5:'Poesia',6:'Storia australiana'},ordine='ta',m=lambda c:c in('Narrativa','Saggistica'))
T('commonwealth',E_,'Commonwealth Book Prize','Commonwealth Book Prize',ti=[0],win='col'); T('commonwealth',E_,'Commonwealth Book Prize','Best Book',ti=[2],win='col'); T('commonwealth',E_,'Commonwealth Book Prize','Best First Book',ti=[3],win='col',m=False)
T('caine',E_,'Caine Prize','Racconto',win='res',cols=dict(r=1,t=4,a=2)); T('ipaf',E_,'International Prize for Arabic Fiction','Romanzo',win='res')
T('dsc',E_,'DSC Prize for South Asian Literature','Romanzo',cols=dict(a=1,t=2)); T('manasian',E_,'Man Asian Literary Prize','Romanzo',win='res',cols=dict(r=1,a=2,t=3))
IRL={}
r_=page(E_,'Irish Book Awards')
for t in r_.select('table.wikitable'):
    y=anno(heads(t)[-1])
    for w in grid(t)[1:]:
        if len(w)<2 or not w[1]: continue
        for q in w[1].raw.split('\n'):
            m=re.match(r'^(?:Junior|Senior)?:?\s*(.+) by (.+)$',q); c=re.sub(r"^(?:TheJournal\.ie|Dubray|Hodges Figgis|Easons?|Bookstation|Specsavers|An Post|Odgers Berndtson|Irish Independent|Bord Gáis Energy|Eason|Avonmore|Hughes & Hughes|National Book Tokens|Ireland AM|RTÉ Radio 1's?|RTE|Argosy|International Education Services|Marian Keyes|John Murray Show|Sunday Independent|Ryan Tubridy|The Journal\.ie|Barnes & Noble|Love Leabhar Gaeilge|Writing\.ie|Miriam Walsh|WHSmith|Tubridy|Listowel Writers' Week)\s+",'',w[0].t)
            if m: add('irishbook',y,c,m[1],m[2],'',lkk(w[1].e,m[1]),E_,bool(re.search('Novel of|Fiction Book of',c)) and not re.search('Non-Fiction|Popular|Crime',c))
esito('irishbook','Irish',[r for r in lib.R if r['p']=='irishbook'])
# --- saggistica, racconti e altro
T('royalsociety',E_,'Royal Society Science Books Prize','Saggistica scientifica',win='res',ti=range(1,5)); T('wolfson',E_,'Wolfson History Prize','Storia'); T('aspen',E_,'Aspen Words Literary Prize','Narrativa',win='res'); T('centerfiction',E_,'Center for Fiction First Novel Prize','Opera prima',win='res')
L('badsex',E_,'Bad Sex in Fiction Award','Bad Sex in Fiction Award',sel='Winners',rx=lambda e,s:[(m[1],re.split(r', (?:presented|by|from|\()|\s\(|;',m[2])[0],'',lkk(e,m[2])) for m in [re.match(r'^(.+?), (.+)$',s)] if m])
# --- Nord Europa
T('nordic',E_,'Nordic Council Literature Prize','Nordic Council Literature Prize',cols=dict(t=2,a=3))
def aug(x,G): return ''
for i,c in ((0,'Libro dell’anno'),(1,'Narrativa'),(2,'Saggistica')): T('august',E_,'August Prize',c,ti=[i],cols=dict(a=2,t=3,e=4),win='all',prima=True)
T('august',E_,'August Prize','Ragazzi',ti=[3],cols=dict(a=3,t=2,e=4),win='all',prima=True)
T('finlandia',E_,'Finlandia Prize','Narrativa',ti=[0],cols=dict(t=3),win='all'); T('finlandia',E_,'Finlandia Prize','Ragazzi',ti=[1],win='all',cols=dict(t=2),m=False); T('finlandia',E_,'Finlandia Prize','Saggistica',ti=[2],cols=dict(t=3),win='all',m=False)
T('glasskey',E_,'Glass Key award','Romanzo giallo nordico',win='all')
def per(rx=r'\s+(?:for|voor|för|za\s+\S+(?:\s+\S+)?)\s+'):
    def f(e,s):
        i=corsivo(e); s=re.sub(r'\s*\((?:postuum|delat|illustr)[^)]*\)','',s)
        if i and s.find(one(i[0]))>3:
            k=s.find(one(i[0])); return [(re.sub(r'[\s,:–-]*(?:\bfor|\bvoor|\bför|\bza [^,]{2,25})?\s*$','',s[:k]),one(i[0]),'',lkk(e,one(i[0])))]
        m=re.split(rx,s,maxsplit=1); return [(m[0],m[1],'',lkk(e,m[1]))] if len(m)>1 else [(m2[1],m2[2],'',lkk(e,m2[2])) for m2 in [re.match(r'^(.+?)(?:, | [–-] |: )(.+)$',s)] if m2]
    return f
BR={'Skjønnlitteratur for voksne':'Narrativa','Skjønnlitteratur':'Narrativa','Barne- og ungdomslitteratur':'Ragazzi','Sakprosa':'Saggistica','Faglitteratur':'Saggistica','Fagbøker/sakprosa':'Saggistica'}
L('brage','no','Brageprisen',lambda s,H:BR.get(H[-1],H[-1]),sel='(?i)prisvinn|vinner|mottak|pris',rx=per(),m=lambda c:c in('Narrativa','Saggistica'))
L('bokhandler','no','Bokhandlerprisen','Bokhandlerprisen',sel='Prismott',rx=per())
L('libris',E_,'Libris Prize','Romanzo',sel='Winners',rx=lambda e,s:[(q[0],q[1],'',lkk(e,q[1])) for q in [re.split(r'\s[–-]\s',s,maxsplit=1)] if len(q)>1])
L('nspublieks','nl','NS Publieksprijs','NS Publieksprijs',sel='Winnaars',rx=per(),skip='oeuvre')
L('griffel','nl','Gouden Griffel','Gouden Griffel',rx=lambda e,s:per()(e,re.sub(r'\.? Met illustraties.*$','',s)))
L('hooft','nl','P.C. Hooft-prijs','P.C. Hooft-prijs',z=True,sel='Gelauw')
COMB('boekenbon','nl','Boekenbon Literatuurprijs',{2:'Boekenbon Literatuurprijs'},ti=range(6))
COMB('boekenbon','nl','Boekenbon Literatuurprijs',{5:'Premio dei lettori'},ti=[3,4],m=lambda c:False)
def swe(e,s):
    i=corsivo(e); m=re.match(r'^(.+), ([^,]+)$',s); return [(m[2],m[1],'',lkk(e,m[1]))] if m else []
L('aretsbok','sv','Årets bok','Årets bok',sel='Pristag',rx=swe)
# --- Est
T('nike',E_,'Nike Award','Premio della giuria',ti=[0],cols=dict(a=1,t=3),win='all'); T('nike',E_,'Nike Award','Premio dei lettori',ti=[1],cols=dict(a=1,t=2),win='all',m=False)
COMB('zajdel','pl','Nagroda im. Janusza A. Zajdla',{1:'Romanzo',3:'Racconto'},ti=[1],sep=1,m=lambda c:c=='Romanzo'); 
L('magnesia',E_,'Magnesia Litera','Libro dell’anno',sel='Books of the Year',rx=lambda e,s:[(q[0],q[1],'',lkk(e,q[1])) for q in [re.split(r':\s',s,maxsplit=1)] if len(q)>1])
T('russianbooker',E_,'Russian Booker Prize','Romanzo',win=lambda w,g:any(c and c.bg=='#b0c4de' for c in w))
def big(e,s):
    m=re.match(r'^(First|Second|Third) prize\s*[—–:-]+\s*(.+?)(?:,? for (?:the |his |her )?(?:[a-z -]+ )?|: |, )(.+)$',s); return [(m[2],one(corsivo(e)[0]) if corsivo(e) else re.sub(r'[“”"«».]','',m[3]),'',None)] if m and m[1]=='First' else []
L('bigbook',E_,'Big Book (award)','Primo premio',sel='Winners',rx=big)
L('maodun',E_,'Mao Dun Literature Prize','Romanzo',sel='Winners',rx=lambda e,s:[(re.sub(r'\s*\([^)]*\)','',m[2]),re.sub(r'\s*\([^()]*\)$','',m[1]),'',lkk(e,m[1])) for m in [re.match(r'^(.+) by (.+)$',s)] if m],skip='^\\d{4}')
# --- Asia
T('akutagawa',E_,'Akutagawa Prize','Premio Akutagawa',ti=[1],win='all',cols=dict(y=1,a=2,t=3,e=4))
for i in (0,1):
    for w in grid(page(E_,'Naoki Prize').select('table.wikitable')[i]):
        if len(w)>3 and w[2] and w[3] and yr(w[0].t):
            pj=lambda q: re.sub(r'\s*\([^()]*(?:lit\.|[\u3040-\u9fff])[^()]*(?:\([^()]*\)[^()]*)*\)','',q).strip(' ,')
            aa=[q.strip() for q in w[2].raw.split('\n') if q.strip()]; tt=[pj(q) for q in w[3].raw.split('\n') if pj(q)]
            if len(aa)==len(tt): cp=list(zip(tt,aa))
            elif len(aa)==1: cp=[(', '.join(tt),aa[0])]
            else: cp=[]; print('NAOKI?',yr(w[0].t),aa,tt)
            for tq,aq in cp: add('naoki',yr(w[0].t),'Premio Naoki',tq,aq,'',lkk(w[3].e,tq),E_,True)
esito('naoki','Naoki',[r for r in lib.R if r['p']=='naoki'])
for i,c in ((0,'Libro dell’anno'),(1,'Narrativa tradotta')):
    y=None
    for w in grid(page(E_,"Japan Booksellers' Award").select('table.wikitable')[i])[1:]:
        if re.fullmatch(r'20\d\d',w[0].t) and w[0] is w[-1]: y=int(w[0].t)
        elif w[0].t=='1' and y: add('hontai',y,c,re.sub(r'\s*\([^()]*[\u3040-\u9fff][^()]*\)','',w[1].raw.split('\n')[0]),w[2].t,w[4].t,w[1].l,E_,i==0)
esito('hontai','Hontai',[r for r in lib.R if r['p']=='hontai'])
YO={'Fiction':'Narrativa','Drama':'Teatro','Poetry and haiku':'Poesia'}
T('yomiuri',E_,'Yomiuri Prize',lambda x,H,G:YO.get(H[-1],H[-1]),ti=[0],win='all',cols=dict(a=1,t=2))
L('tanizaki',E_,'Tanizaki Prize','Premio Tanizaki',sel='Winners',rx=lambda e,s:[(m[1],re.sub(r'\s*\([^()]*[\u3040-\u9fff][^()]*\)','',m[2]),'',lkk(e,m[2])) for m in [re.match(r'^(.+?) for (.+)$',s)] if m])
if __name__=='__main__': fine('r_li3.json')
