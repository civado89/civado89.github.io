from gen import *
F='fr'
A3=dict(y=0,a=2,t=3,e=4)
def TF(p,t,c,ti=(0,),m=True,cols=A3): T(p,F,t,c,ti=list(ti),cols=cols,win='all',m=m)
TF('goncourt','Prix Goncourt','Prix Goncourt'); TF('renaudot','Prix Renaudot','Prix Renaudot'); TF('femina','Prix Femina','Prix Femina'); TF('femina','Prix Femina étranger','Femina étranger')
TF('medicis','Prix Médicis','Prix Médicis'); TF('medicis','Prix Médicis étranger','Médicis étranger'); TF('medicis','Prix Médicis essai','Médicis essai')
TF('interallie','Prix Interallié','Prix Interallié',cols=dict(y=0,a=1,t=2,e=3)); TF('academie',"Grand prix du roman de l'Académie française","Grand prix du roman"); TF('lyceens','Prix Goncourt des lycéens','Goncourt des lycéens')
TF('livreinter','Prix du Livre Inter','Prix du Livre Inter'); TF('libraires','Prix des libraires','Prix des libraires'); TF('deuxmagots','Prix des Deux Magots','Prix des Deux Magots'); TF('decembre','Prix Décembre','Prix Novembre',m=True); TF('decembre','Prix Décembre','Prix Décembre',ti=[1]); TF('flore','Prix de Flore','Prix de Flore'); TF('cinqcont','Prix des cinq continents de la francophonie','Prix des cinq continents')
def pub(t):
    """separa ' (Editore), traduit...' o ' - Editore' in coda"""
    t=re.sub(r',?\s*traduit.*$|,?\s*trad\. .*$','',t); m=re.match(r'^(.+?)\s*\(([^()]{2,50})\)\W*$',t)
    if m and not re.search(r'\d{4}',m[2]): return m[1],m[2]
    m=re.match(r'^(.+)\s+[-–]\s+([^-–]{2,40})$',t)
    return (m[1],m[2]) if m else (t,'')
def pour(e,s):
    s=re.sub(r'\s*\((?:pseudonyme|traduit|ex)[^()]*(?:\([^()]*\))?[^()]*\)','',s.strip(' ;')); out=[]
    m=re.match(r'^(.+?),?\s+pour\s+(.+)$',s) or re.match(r'^(.+?)\s*(?:: | [–-] |, )(.+)$',s)
    if not m: return []
    t,ed=pub(m[2]); return [(m[1],t,ed,lkk(e,t))]
L('elle',F,'Grand prix des lectrices de Elle',lambda s,H:'Romanzo' if re.search('roman',H[-1]) and 'polic' not in H[-1] else 'Giallo' if 'polic' in H[-1] else 'Saggio o documento' if 'document' in H[-1] else H[-1],sel='tégorie',rx=pour,m=lambda c:c=='Romanzo')
L('meilleur',F,'Prix du Meilleur livre étranger',lambda s,H:'Saggio' if 'Essai' in H[-1] else 'Romanzo o poesia',sel='ivre étranger',m=lambda c:c!='Saggio',rx=pour)
def parr(e,s):
    m=re.match(r'^(.+) (?:par|de|d’|d\') ?([A-ZÉÀ].+)$',s); 
    return [(re.sub(r'\s*\([^)]*\)','',m[2]),pub(m[1])[0],'',lkk(e,m[1]))] if m else pour(e,s)
def parx(e,s):
    if ' par ' in s: a,b=s.rsplit(' par ',1); return [(re.sub(r'\s*\([^)]*\)','',b),pub(a)[0],'',lkk(e,a))]
    return parr(e,s)
L('policiere',F,'Grand prix de littérature policière',lambda s,H:'Romanzo francese' if re.search('fran',' '.join(H)) else 'Romanzo straniero',sel='Romans',rx=parx)
L('orfevres',F,'Prix du Quai des Orfèvres','Prix du Quai des Orfèvres',sel='Lauréats',rx=pour)
L('rosny',F,'Prix Rosny aîné',lambda s,H:'Romanzo' if 'Roman' in H[-1] else 'Racconto',sel='catégorie',rx=pour,m=lambda c:c=='Romanzo')
L('rossel',F,'Prix Victor-Rossel','Prix Victor-Rossel',sel='lauréats',rx=pour)
def mdp(e,s):
    q=s.split(', '); return [(q[0],', '.join(q[1:-1]) if len(q)>2 else q[1],q[-1] if len(q)>2 else '',lkk(e,', '.join(q[1:-1])))] if len(q)>1 else pour(e,s)
L('maisonpresse',F,'Prix Maison de la Presse',lambda s,H:'Romanzo' if 'roman' in H[-1] else 'Documento',sel='catégorie|document',rx=mdp,m=lambda c:c=='Romanzo')
# --- Spagna e America Latina
T('planeta','es','Premio Planeta de Novela','Premio Planeta',ti=[0],cols=dict(a=1,t=2),win='all'); T('nadal','es','Premio Nadal','Premio Nadal',cols=dict(a=1,t=2),win='all')
def porr(e,s):
    s=re.sub(r'\s*\([^()]*\d{4}[^()]*\)','',s.split(' / ')[0]); s=re.sub(r'\s*\(\dº\)','',s); m=re.match(r'^(.+?),?\s+por\s+(.+)$',s); 
    return [(m[1],re.split(r'\s*[(;]|\. ',m[2])[0].strip(' .'),'',lkk(e,m[2]))] if m else []
L('nacionalnarrativa','es','Premio Nacional de Narrativa (España)','Premio Nacional de Narrativa',rx=porr,y0=1977,sel='(?i)narrativa')
T('alfaguara','es','Premio Alfaguara de Novela','Premio Alfaguara',cols=dict(t=1,a=2),win='all'); T('gallegos','es','Premio Internacional de Novela Rómulo Gallegos','Premio Rómulo Gallegos',ti=[0],cols=dict(y=1,t=2,a=3),win='all')
T('herralde','es','Premio Herralde','Premio Herralde',ti=[0],cols=dict(y=0,a=1,t=3),win='all'); T('bibliotecabreve','es','Premio Biblioteca Breve','Premio Biblioteca Breve',ti=[0],cols=dict(t=1,a=2),win='all'); T('bibliotecabreve','es','Premio Biblioteca Breve','Premio Biblioteca Breve',ti=[1],cols=dict(t=1,a=2),win='all')
L('criticaes','es','Premio de la Crítica de narrativa castellana','Narrativa castigliana',sel='(?i)premiados',rx=porr); T('hammett','es','Premio Dashiell Hammett','Premio Hammett',cols=dict(a=1,t=2),win='all')
T('saramago','pt','Prémio José Saramago','Prémio José Saramago',cols=dict(t=1,a=2),win='all')
r=page('pt','Prêmio Oceanos').select('table.wikitable')[0]
for w in grid(r)[1:]:
    y=yr(w[0].t); a,t,c=[x.raw.split('\n') for x in (w[1],w[3],w[4])]
    for i,x in enumerate(a):
        x_=re.sub(r'^\d\.º\s*','',x); 
        if x.startswith('1.º') or not re.match(r'\d\.º',x) and len(a)==1 or y>=2020 and not re.match('[2-9]',x):
            if i<len(t): add('oceanos',y,'Primo premio',t[i],x_,'',lkk(w[3].e,t[i]),'pt',True)
esito('oceanos','Oceanos',[r for r in lib.R if r['p']=='oceanos'])
T('saopaulo','pt','Prêmio São Paulo de Literatura','Libro dell’anno',ti=[0],cols=dict(a=1,t=2),win='all')
T('saopaulo','pt','Prêmio São Paulo de Literatura','Esordio',ti=[1],cols=dict(a=1,t=2),win='all',m=False)
# --- Germania, Austria, Svizzera
D_='de'
T('buchpreis',D_,'Deutscher Buchpreis','Deutscher Buchpreis',cols=dict(a=1,t=2,e=3),win='all'); 
for i,c in enumerate(('Narrativa','Saggistica','Traduzione')): T('leipzig',D_,'Preis der Leipziger Buchmesse',c,ti=[i],cols=dict(a=1,t=2,e=3 if i<2 else 4),win='all',m=i<2)
def bac(e,s):
    m=re.match(r'^(.+?): (.+)$',s.split(' Deutschlandfunk')[0]); return [(m[1],re.sub(r'\s*\([^()]*\)$','',m[2]),'',None)] if m else []
for H,e in blocchi(page(D_,'Ingeborg-Bachmann-Preis')):
    if e.name=='li' and re.search('Preisträger',' '.join(H)) and not e.find_parent('li'):
        l=txt(e).split('\n'); m=re.match(r'^(\d{4}):? ?(?:Ingeborg-Bachmann-Preis: )?(.+?): (.+)$',l[0])
        if m and not re.search('bis|Juryvor',l[0]): add('bachmann',int(m[1]),'Ingeborg-Bachmann-Preis',m[3],m[2],'',lkk(e,m[3]),D_,True)
esito('bachmann','Bachmann',[r for r in lib.R if r['p']=='bachmann'])
r=page(D_,'Deutscher Krimi Preis').select('table.wikitable')[0]
for w in grid(r)[1:]:
    y=yr(w[0].t)
    for k,c in ((1,'Romanzo di lingua tedesca'),(2,'Romanzo straniero')):
        for x in re.split(r'\n|(?=\b\d\. [A-ZÀ-Ž])',w[k].raw):
            m=re.match(r'^1\. (.+?)\s+[–-]\s+(.+?),?\s*$',x.strip())
            if m and y: add('krimi',y,c,re.sub(r'\s*\((?:dt|Origin|OT)[^()]*\)$','',m[2]),m[1],'',lkk(w[k].e,m[2]),D_,True)
esito('krimi','Krimi',[r for r in lib.R if r['p']=='krimi'])
T('schweizer',D_,'Schweizer Buchpreis','Schweizer Buchpreis',cols=dict(a=1,t=2),win='all'); L('osterreich','en','Austrian Book Prize','Österreichischer Buchpreis',sel='main prize',rx=lambda e,s:[(q[0],q[1],'',lkk(e,q[1])) for q in [re.split(r':\s',s,maxsplit=1)] if len(q)>1])
GP={'Roman francophone':'Romanzo francofono','Roman étranger':'Romanzo straniero','Nouvelle francophone':'Racconto francofono','Nouvelle étrangère':'Racconto straniero','Roman pour la jeunesse':'Romanzo per ragazzi','Roman jeunesse':'Romanzo per ragazzi','Traduction':'Traduzione','Essai':'Saggio'}
def gpic(s,H): return next((v for k,v in GP.items() if H[-1].lower().startswith(k.lower())),'')
def gpir(e,s):
    if ' par ' not in s: return []
    a,b=s.rstrip(' ;.').rsplit(' par ',1); return [(re.sub(r'\s*\([^)]*\)','',b),a,'',lkk(e,a))]
print(sorted({H[-1] for H,e in blocchi(page('fr',"Grand prix de l'Imaginaire")) if e.name=='li' and len(H)>1}))
L('imaginairelibri','fr',"Grand prix de l'Imaginaire",gpic,sel='^(?!.*(?i:bande|manga|comics|album)).*(?i:roman|nouvelle|essai)',rx=gpir,m=lambda c:c.startswith('Romanzo') and 'ragazzi' not in c)
seen=set()
for H,e in blocchi(page('de','Kurd-Laßwitz-Preis')):
    if e.name=='li' and len(H)>2 and H[1]=='Bester Roman' and H[2] not in seen:
        l=txt(e).split('\n')[0]; q=re.split(r', |: ',l,maxsplit=1); seen.add(H[2])
        if len(q)>1 and re.match(r'\d{4}',H[2]): add('kurdlasswitz',int(H[2][:4]),'Miglior romanzo',q[1],q[0],'',lkk(e,q[1]),'de',True)
esito('kurdlasswitz','KLP',[r for r in lib.R if r['p']=='kurdlasswitz'])
if __name__=='__main__': fine('r_li4.json')
