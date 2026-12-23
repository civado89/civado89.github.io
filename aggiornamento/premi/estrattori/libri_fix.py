import re
from collections import defaultdict
_md=defaultdict(int)
def mk(r,**k): return dict(r,**k)
TR=re.compile(r',? (?:with|and) ([^()]+?) \(trans\.?\)$|\s*\((?:trans(?:\.|lated by)?|translated by) ([^()]+)\)$')
IL=re.compile(r',? (?:with|and|og) ([^()]+?) \((?:illus|ill|illustrator|photographer|color)\.?\)$|, ([^,()]+) \((?:ill|color)\.\)$')
AC={'Miglior libro':''}
import unicodedata
def nz(t): return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',t.lower()))
def correggi(r):
    p,y,t,au,c=r['p'],r['y'],r['t'],r['au'],r['c']
    # --- regole generali
    if r['z']: r['t']=t=re.sub(r'\s*\((for |zusammen|posthum|erkrankt|PRAESA)[^()]*\)|, (no acudió.*|recusou|recuso.*)$|, \((no acudió|recusou).*$','',t).strip(' ,')
    m=TR.search(au)
    if m: r['n']='trad. '+(m[1] or m[2]).replace(' and ',' e '); r['au']=au=au[:m.start()].strip(' ,')
    m=IL.search(au)
    if m: r['n']='con '+(m[1] or m[2]); r['au']=au=au[:m.start()].strip(' ,')
    au=re.sub(r'\s*\((eds?\.?|editors?|red\.?|historian|écrivaine|Completed and edited[^()]*|first self-published[^()]*|traduzione|racconto inedito|refused)\)|\s*\(\)','',au); au=re.sub(r'\s*\((first|Completed)[^()]*$','',au); au=re.sub(r' - (?=[A-Z][a-zé]+ [A-Z])',', ',au) if p in('bancarellino',) else au
    au=re.sub(r' \((?:as )?(T\. Kingfisher|Anson MacDonald|Romain Gary|Felton Ronald Oliver)\)',r' (\1)',au).replace(' , ',', ').replace('  ',' '); r['au']=au.strip(' ,;')
    r['t']=t=re.sub(r', ed$','',t); r['ed']=re.sub(r'^\(SEI\) ','SEI ',r['ed']).strip(' .[]') if 'S.E' not in r['ed'] else r['ed']
    r['t']=t=re.sub(r',? \(\d{4}–present\)$','',t); r['au']=r['au'].replace(' with,',' con')
    if re.match(r'Award withheld|Nagrody nie|No se falla|No award',t): return []
    if c=='Premio dei lettori' and p=='boekenbon': r['m']=0
    # --- premi per l'opera intera
    if re.search(r"^(pour )?(l'ensemble de son œuvre|leur œuvre)|^(la sua intera opera|l'?opera omnia)",t,re.I) and p!='meilleur': return [mk(r,t=au,au='',n='per l’insieme dell’opera' if 'guerre' not in t else 'per il lavoro durante la guerra',z=1)]
    if p=='pavese':
        m=re.match(r'^(?:(.+) per )?la sezione (\w+)$',t)
        if m: return [mk(r,t=a.strip(),au='',n='',c=m[2],z=1) for a in re.split(r' e ',(m[1]+' e ' if m[1] else '')+au)]
        if 'Marcel Déat' in t: return [mk(r,t='Marcel Déat, il fantasma di Vichy',au='Massimo Novelli'),mk(r,t='Magnificat per solisti e coro',au='Patrizia Consolo',l=None),mk(r,t='Figure dell’Italia civile',au='Pier Franco Quaglieni',l=None)]
        r['t']=re.sub(r' pubblicato nel \d{4} da$','',t); r['au']=r['au'].replace(';',','); 
    if p=='mondello':
        if y==1981 and 'Simoncelli' in t: return []
        if 'Ripellino' in t: return [mk(r,t='Angelo Maria Ripellino e Ela Ripellino',z=1)]
        if 'bancaria' in t or 'Sellerio' in t: return [mk(r,t=t.replace('Targa Archimede a ',''),z=1)]
        if 'Gattopardo' in c: return [mk(r,c='Premio speciale per la traduzione',t=a,au='',n=n,z=1) for a,n in (('Elena Dmitrieva','per la traduzione russa del Gattopardo'),('Jean-Paul Manganaro','per la traduzione francese del Gattopardo'))]
        if 'raccontarla' in t: return [mk(r,c='Traduzione',t='Vivere per raccontarla',au='Gabriel García Márquez',n='trad. Angelo Morino')]
        if not r['au'] and not r['z'] and (y>=2014): w=t.split(' ',2); r['t'],r['au']=w[2],' '.join(w[:2])
        c=c.replace('Straniero','straniero').replace('Traduzion','Traduzione').replace('Traduzionee','Traduzione')
        if re.search('Autore italiano',c) and not re.search('memoria|SuperMondello',c): c='Premio Autore italiano'
        elif re.search('Autore straniero',c): c='Premio Autore straniero'
        elif re.search('raduzione',c): c='Traduzione'
        elif re.search('Mondello Critica|alla Critica|Saggistica',c): c='Critica letteraria e saggistica'
        elif re.search('^Supermondello|SuperMondello',c): c='Supermondello'
        elif re.search('Presidente',c,re.I): c='Premio del Presidente'
        elif re.search('Giuria',c): c='Premio speciale della Giuria'
        elif 'Buttitta' in c: c='Premio Ignazio Buttitta'
        elif 'Cinque continenti' in c: c='Premio Cinque continenti'
        elif c=='Opera prima poetica': c='Opera prima, poesia'
        elif c=='Opera prima narrativa': c='Opera prima, narrativa'
        elif c=='Premio Opera Italiana e Premio Mondello Giovani': c='Premio Autore italiano'
        r['c']=c; r['m']=int(bool(re.search(r'^(Supermondello|Premio Autore italiano|Narrativa|Letteratura|Premio Mondello)$',c)))
    if p=='vittorini' and 'Super Premio' in t: return []
    if p=='basilicata':
        r['c']=c.replace(' (parziale)','').replace(', presidenza Regione Basilicata',''); m=re.match(r'^(.+?),? ((?:Sellerio|Neri Pozza|Bompiani|Mondadori|Feltrinelli|edizioni Mondadori)[^,(]*),? ?\(?(.*?)\)?$',t.replace(', Neri',' Neri'))
        if m and 'speciale' in c: r['t'],r['ed'],r['n']=m[1].strip(' ,'),re.sub(r'edizioni | editore','',m[2]).strip(' -').replace(' - menzione speciale',''),m[3].strip(' ,')
        if m and 'menzione' in m[2]: r['n']='menzione speciale'
        if re.search('omnia',t): return [mk(r,t=au,au='',n='per l’opera omnia',z=1)]
    if p=='rhegium':
        if y==2006 and 'Lepisma' in t: return [mk(r,t='Lettura critica della poesia di R. Fucini',au='Fabia Baldi',ed='Lepisma'),mk(r,t='Il Molise medievale e moderno',au='Giovanni Brancaccio',ed='Edizioni Scientifiche Italiane' if 'S.E.I' not in r['ed'] else 'S.E.I.',l=None)]
        if t=='Premio Gaetano Cingari': return [mk(r,t=au,au='',n='Premio Gaetano Cingari',z=1)]
    if p=='pozzale':
        m=re.match(r'^(.+?), (Einaudi|Carocci), .*?\d{4}(?: \((.+)\))?$',t)
        if m: r['t'],r['ed'],r['n']=m[1],m[2],m[3] or ''
    if p=='andersen':
        if 'Attilio' in t: return []
        if 'Donzelli' in t: return [mk(r,t='Fiabe, novelle e racconti siciliani',au='Giuseppe Pitrè',ed='Donzelli',n='all’editore, per la pubblicazione')]
        if y==2019 and 'tempesta' in t: return [mk(r,au='Michela Murgia, The World of Dot, Paolo Bacilieri',ed='Salani'),mk(r,t='Le amiche che vorresti e dove trovarle',au='Beatrice Masini, Fabian Negrin',ed='Giunti',l=None)]
        if y==2015 and t=='Fuori fuoco': return [mk(r,au='Chiara Carminati',ed='Bompiani'),mk(r,t='Il giorno degli eroi',au='Guido Sgardoli',ed='Rizzoli',l=None),mk(r,t='La piccola grande guerra',au='Sebastiano Ruiz Mignone',ed='Lapis',l=None)]
        if t=='Libertà': r['au'],r['n']='Paul Éluard','trad. Franco Fortini'
        r['ed']=r['ed'].lstrip('#')
    if p=='morante' and t=='Kritik': r['au'],r['n']='Paola Villani','consegnato nel 2026'
    if p=='stresa':
        m=re.match(r'^(.+?) di ([A-Z][\w\']+(?: [\w\'.]+)+)$',au)
        if m: r['t'],r['au']=t+' di '+m[1],m[2]
    if p=='urania': r['au']=re.sub(r'^con ','',r['au'])
    if p=='pulitzerlibri': r['au']=r['au'].replace(', assisted by',', con'); r['t']=re.sub(r'^\.\.\.','',r['t'])
    if p=='goodreads': r['au']=re.sub(r'\s*\((narrator|readers)\)','',r['au']).replace(' and ',', '); r['au']=re.sub(r'\s*,\s*',', ',r['au'])
    if p=='griffin':
        m=re.match(r'^(.+?),? by (.+)$',t)
        if m: r['t']=m[1]; r['n']='trad. '+(au or r['n'].replace('trad. ','')); r['n']=r['n'].replace(' and ',' e '); r['au']=m[2]
    if p in('hugolibri','nebula','locus'):
        r['au']=re.sub(r' \((Chinese|Dutch)\)','',au)
        if '(translator)' in au: return []
        r['ed']=re.sub(r' \(original\).*$','',r['ed']); r['t']=re.sub(r' \(also known as (.+)\)$',r' (\1)',r['t'])
    if r['p'] in('nebula','agatha','barry','macavity','caine') and len(r['ed'])>60: r['ed']=''
    if p=='anthony':
        r['t']=re.sub(r'^"([^"]+)" from .*$',r'\1',r['t'])
        if c=='Film': return []
    if p=='otherwise' and ';' in r['ed']: r['ed']=''
    if p=='asturias' and r['z'] and ',' in r['t']: return [mk(r,t=a.strip()) for a in r['t'].split(',')]
    if p=='camoes' and 'Pepetela' in t: r['t']='Pepetela'
    if p=='friedenspreis' and ' und ' in r['t']: return [mk(r,t=a) for a in r['t'].split(' und ')]
    if p=='boekenbon':
        if t in('fictie','non-fictie') or t.startswith('Ester'): return []
        if t=='Tot alles in beweging komt': r['au']='Ester Naomi Perquin'
    if p=='magnesia': r['t']=re.sub(r'\s*\((?!.*Románo)[^()]*\)?$','',t).split(' (Stories')[0]
    if p=='russianbooker': r['t']=re.sub(r'^[^("]*[\u0400-\u04ff][^("]*\(?\s*"?','',t).strip(' ")') or t
    if p=='maodun':
        _md[y]+=1
        if y>=2011 and _md[y]>5: return []
        if y==1991 and _md[y]>5: r['c']='Premio onorario'; r['m']=0
    if p=='dsc':
        m=re.match(r'^(.+?),? \((?:Translated by ([^,]+), )?([^()]+)\)$',t)
        if m: r['t'],r['ed']=m[1],re.split(', ',m[3])[0]; r['n']='trad. '+m[2] if m[2] else ''
    if p=='badsex' and y==2019: return [mk(r,t='The Office of Gardens and Ponds',au='Didier Decoin'),mk(r,t='Pax',au='John Harvey',l=None)]
    if p=='elle' and 'Stora' in t: return [mk(r,t='Algérie 1954-1962',au='Benjamin Stora, Tramor Quémeneur',ed='Les Arènes'),mk(r,t='Nos étoiles ont filé',au='Anne-Marie Revol',ed='Stock',l=None)]
    if p=='maisonpresse':
        m=re.match(r"^(.+?) pour (.+)$",au)
        if m: r['ed'],r['au'],r['t']=t,m[1],m[2]
        m=re.match(r'^(.+), ([^,]*[EÉeé]ditions[^,]*)$',r['t'])
        if m: r['t'],r['ed']=m[1],m[2]
        if re.fullmatch(r'\d{4}',r['ed']): r['ed']=''
    if p=='meilleur':
        if "l'ensemble" in t: q={1998:('Une comédie légère','Eduardo Mendoza'),2000:('Pastorale américaine','Philip Roth')}[y]; return [mk(r,t=q[0],au=q[1],ed={1998:'Seuil',2000:'Gallimard'}[y],n='e per l’insieme dell’opera')]
        o=re.search(r'titre original,? ?:? ?([^()]+?)(?:, \d{4})?\)?$',t+' '+r['n']); t=re.sub(r'\s*\(titre original.*$|, adapté du.*$|, Sakmė.*$','',t); m=re.match(r'^(.+?) \(([A-ZÉ][^()]*)\)$',t)
        if m and 'tome' not in m[2]: t,r['ed']=m[1],m[2]
        r['t']=t; r['n']='' ; r['au']=re.sub(', M$','',r['au'])
        if o and not re.search('[\u0590-\u05ff]',o[1]): r['n']='titolo originale: '+o[1].strip(' .,')
    if p=='irishbook': r['t']=re.sub(r' by Norah Patten.*$','',r['t']); r['au']='Norah Patten, Jennifer Farley' if au=='Jennifer Farley' and 'Shooting' in t else r['au'].replace(' (Irish author)','')
    if p=='andersen' and t=='Le cronache': r['t'],r['au']='Le cronache di Harris Burdick','Chris Van Allsburg e autori vari'
    if p=='nspublieks' and 'Bijbel' in t: r['au']='autori vari'
    if p=='planeta' and 'Carmen Mola' in au: r['au']='Carmen Mola (Jorge Díaz, Agustín Martínez, Antonio Mercero)'
    if p=='herralde': r['au']=re.sub(r', \(el autor.*$|\s*\(seudónimo\)','',r['au'])
    if p=='bibliotecabreve': r['t']=re.sub(r' \((Por|prohibida).*$','',t)
    if p=='oceanos':
        m=re.match(r'^(Prosa|Poesia) - (.+)$',au)
        if m: r['c'],r['au']=r['c']+', '+m[1].lower(),m[2]
    if p=='pmla' and '(illustrator)' in r['au']: r['au']=r['au'].replace(' (illustrator)','')
    if p=='printz' and 'written by' in r['au']: r['au']='A. S. King e altri'
    if p=='bancsport': r['au']=r['au'].replace('Jacqes','Jacques')
    if p=='galileo' and t=='@': return []
    if p=='gallegos' or p=='alfaguara': r['t']=re.sub(r'^«|»$','',r['t'])
    if p=='buchner':
        if 'vergeben' in r['t']: return []
        r['t']=re.sub(r' \d$','',r['t'])
    if p=='gallegos' and r['t']=='Suspendido': return []
    if p=='otherwise' and 'n hold' in r['t']+r['au']: return []
    if p=='akutagawa' and 'refused' in r['au']: r['au']='Takagi Taku'; r['n']='premio rifiutato'
    if p=='mondello':
        for a_,t_ in (('Emanuele Tonon','Fervore'),('Claudia Durastanti','Missitalia'),('Teresa Ciabatti','Donnaregina'),('Rosa Matteucci','Cartagloria'),('Antonella Lattanzi','Chiara')):
            if r['t']==a_+' '+t_: r.update(t=t_,au=a_,z=0,l=None)
        if r['t']=='Misticanze e Marco Paolini': g=dict(r); r['t']='Misticanze'; g.update(t='Marco Paolini',au='',z=1,l=None); return [r,g]
    if p=='imaginairelibri' and y==2007 and r['t'].startswith('Tobie'):
        g=dict(r); r.update(t='Tobie Lolness, tome 1 : La Vie suspendue',au='Timothée de Fombelle',l=None); g.update(t='La Trilogie de Bartiméus',l=None); return [r,g]
    # --- righe strane viste nel controllo a campione
    r['au']=re.sub(r'(,\s*)+(?=&)',' ',re.sub(r',(\s*,)+',',',r['au'])).replace('&,','&').replace('  ',' ').strip(' ,')
    r['au']=re.sub(r'^[^:(]*(?:ezione|utore italiano|ungdom)[^:(]*: ','',r['au'])
    mm=re.search(r', (?:illustrated by|illus\.? by|illus\.|two illustrators)\s*(.*)$',r['au'])
    if mm: r['au']=r['au'][:mm.start()]; r['n']=('illustrazioni di '+mm[1]) if mm[1] and mm[1]!='the author' else ''
    mm=re.search(r', translated by (.+)$',r['au'])
    if mm: r['au']=r['au'][:mm.start()]; r['n']='trad. '+mm[1]
    mm=re.search(r', (?:editore|edizioni) (.+)$',r['t'])
    if mm and p in('basilicata','racalmare'): r['ed']=mm[1]; r['t']=r['t'][:mm.start()]
    def pers(n=''): r['t'],r['au'],r['z'],r['n'],r['ed'],r['l']=r['au'],'',1,n,'',r['l'] if r['l'] and nz(r['l'].split(':',1)[-1])==nz(r['au']) else None
    if p=='mondello' and 'giudice monocratico' in r['t']: pers()
    if p=='mondello' and y==1988 and 'Gorba' in r['t']:
        g=dict(r); pers('per il teatro'); g.update(t='Michail Gorbačëv',au='',z=1,n='',l=None); return [r,g]
    if p=='viareggio' and r['t']=="l'opera complessiva": pers("per l'opera complessiva")
    if p=='racalmare' and r['t']=='alla memoria': pers('alla memoria')
    if p=='brage' and r['t'].startswith('norsk skjønn'): r.update(t='NORLA',au='',z=1,l=None,n='centro per la letteratura norvegese all’estero')
    if p=='brage' and r['t']=='forlagsredaktør': pers('redattrice editoriale')
    if p=='andersen' and r['t']=='e un Punto Rosso': r['t']='... e un Punto Rosso'
    if p=='rossel' and y==1947: r.update(t='Contes pour Caprine',au='Maurice Carême')
    if p=='rossel' and y==1949: r.update(t='Le bonheur est pour demain...',au='Jean Welle')
    if p=='jtb' and r['t'].startswith('Monkey by'): r.update(t='Monkey',au="Wu Cheng'en",n='trad. Arthur Waley')
    if p=='imaginairelibri' and r['t'].startswith('préface de'): r['t']='Prefazione a La Pulpe et la Moëlle'
    return [r]
SS,SD,RS='Storico scientifica','Storico divulgativa','Romanzo storico'
AGG=[('dublin',2020,'Dublin Literary Award','Milkman','Anna Burns','Faber and Faber'),('acqui',2019,SS,"Prove tecniche di rivoluzione: l'attentato a Togliatti",'Giuseppe Pardini','Luni Editrice'),('acqui',2019,SS,'La guerra tedesca: una nazione sotto le armi','Nicholas Stargardt','Neri Pozza'),('acqui',2019,SD,"Quando c'era l'Urss: 70 anni di storia culturale sovietica",'Gian Piero Piretto','Raffaello Cortina Editore'),('acqui',2019,RS,'Ricorda il colore della notte','Mattia Bernardo Bagnoli','Piemme'),
('acqui',2020,SS,'Il sovversivo. Concetto Marchesi e il comunismo italiano','Luciano Canfora','Laterza'),('acqui',2020,SD,'L’Italia sullo schermo. Come il cinema ha raccontato l’identità nazionale','Gian Piero Brunetta','Carocci'),('acqui',2020,RS,'Il silenzio di Veronika','Mariapia De Conto','Santi Quaranta'),
('acqui',2021,SS,'Ei fu. La morte di Napoleone','Vittorio Criscuolo','Il Mulino'),('acqui',2021,SS,"Fra servitù e servizio. Storia della leva in Italia dall'Unità alla Grande Guerra",'Marco Rovinello','Viella'),('acqui',2021,SD,'La moda della vacanza. Luoghi e storie. 1860-1939','Alessandro Martini, Maurizio Francesconi','Einaudi'),('acqui',2021,RS,'Rubens giocava a pallone','Stefano Muroni','Pendragon'),
('galileo',2025,'Premio Galileo','Troppi','Alfonso Lucifredi','Codice'),('galileo',2026,'Premio Galileo','La coda di Straub. Da cura miracolosa a minaccia globale: l’oppio e l’era del Fentanyl','Stefano Massarelli','Piano B')]
AGG+=[]
def aggiunte(): return [dict(p=p,y=y,c=c,t=t,au=a,ed=e,l=None,m=1,n='',z=0,a='l') for p,y,c,t,a,e in AGG]
