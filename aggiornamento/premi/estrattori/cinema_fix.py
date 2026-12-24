# pulizia dei dati del cinema: nomi, note, doppioni della stessa vittoria
import re
from collections import defaultdict
CODA=re.compile(r"(?:\s+(?:per|for|pour|por|für|e|ed|and|&|et|y|und|di|by|de|as|with|from))?\s*[(\[–—,;:-]*\s*$",re.I)
NOP=re.compile(r"^(festival cancel|sin competici|non assegnat|no se realiz|not award|no award|n/?a$|none|various|tba|tbd|vacant|desierto|cancel|annull|film |regia di|prodotto|di [A-Z].*«|per |scripted$|unscripted$|\W*$|the cast$|david speciale|unknown|to be|did not|results?|winner|vincit)",re.I)
def togli(s):
    s=re.sub(r'\s+',' ',s or '').replace(' ,',',').strip()
    s=re.sub(r'^\s*[•·*–—-]+\s*','',s); s=re.sub(r'\(\s*\)|\[\s*\]','',s)
    for _ in range(3): s=CODA.sub('',s) if s.count('(')>=s.count(')') or not s.endswith(')') else s
    if s.count('(')>s.count(')'): s=s.rsplit('(',1)[0].strip()
    if s.count(')')>s.count('('): s=s.replace(')','',1).strip() if s.startswith(')') else re.sub(r'\)\s*$','',s).strip()
    return re.sub(r'\s{2,}',' ',s).strip(' ,;:–—')
def nomi(a):
    a=re.sub(r"\s*[–—-]\s*[\d .,]+\s*(spettator|admiss).*$",'',a,flags=re.I)
    a=re.sub(r"\s*\((?:tie|ex aequo|head|dept|producer|director|winner|screenplay|story|adaptation|dialogue|lyrics|music|musica|testo|posthum)[^()]*\)",'',a,flags=re.I)
    a=re.sub(r'^(?:screenplay|story|written|directed|produced|adapted|adaptation|music|lyrics|sceneggiatura|regia|regie|réalisé|réalisation|scénario|dirección|director|directors?|producers?|musica)\s*(?:by|di|par|de|:)\s*[:]?\s*','',a,flags=re.I)
    a=re.sub(r'\s+-\s*(?:,\s*|e |ed |and )',', ',a); a=re.sub(r'^(?:e|and|et)\s*[-–]?\s+(?=[A-Z])','',a); a=re.sub(r'^(?:di|by|de)\s+(?=[A-Z])','',a)
    a=re.sub(r"\s+per\s+(?=e[d]? )",' ',a); a=re.sub(r"(?<=[a-zà-ÿ])\s+[–-]\s+;?\s*(?:e |ed )?(?=[A-ZÀ-Ý][a-zà-ÿ]+ [A-ZÀ-Ýd])",', ',a); a=re.sub(r"\s*,?\s*\b(alla memoria|posthumous(ly)?|à titre posthume)\b",'',a,flags=re.I)
    a=re.sub(r"\s+(?:won\b.*|for (?:his|her|their) (?:role|cinematograph|production|work|performance)\b.*)$",'',a) # «ha vinto per il ruolo di…»
    a=re.sub(r"\s*\[(?:also|with)[^\]]*\]|\s*\((?:actor|actress|\d{1,2})\)|^\(dir\. |^\((?=Independent)|^\|",'',a); a=re.sub(r"^(?:Golden|Silver|Bronze) Stallion: (?:by|of|de) ",'',a)
    a=re.sub(r"\s*(?:\d\s*º posto.*|a pari merito.*)$",'',a)
    a=re.sub(r"[,\s]*\((?:nominated for the Academy Award|film director|film editor|Universal Pictures[^()]*)\)|\s*•.*$|\s+per (?:il film |tratto|adattamento).*$|^Cinema$|^(?:Cinema|Produktion):\s*(?:di\s+)?",'',a)
    a=re.sub(r"\s*[–-]?\s+/\s+",', ',a); a=re.sub(r",\s*,",',',a); a=re.sub(r"(\be|\band|,) (?:di|by) (?=[A-Z])",r'\1 ',a)
    a=togli(a); return '' if re.match(r'^(?:n/a|NC|\W*)$',a,re.I) else a
def persone(t):
    """una riga con più premiati alla carriera diventa più righe"""
    v=[x for x in re.split(r'\s*[,;\n]\s*|\s+(?:e|ed|and|&|et|y|und|och|og)\s+',t) if x]
    if len(v)>1 and all(re.match(r"^(?:[A-ZÀ-ÝŁŚŽČŠØÅ][\w'’.\-]*\.?\s+)(?:(?:de|di|von|van|del|della|da|la|le|der|den|du|el|al|af|ter|bin|dos|d')\s*)*[A-ZÀ-ÝŁŚŽČŠØÅ]",x) for x in v): return v
    return [t]
CARR=re.compile('carriera|onorari|speciale|onore|donostia|europeo$|Rivelazioni|Career|Lifetime|Visconti|Clair|Cristaldi|Glory|Vision',re.I)
GEN={'Drama':'per i drammatici','Comedy':'per le commedie','Musicals':'per i musicali','Musical':'per i musicali','Documentary':'per i documentari','Best Social Film':'film sociale','Best Animation Design':'disegno animato','Best Adventure and Crime Film':'avventura e poliziesco','Best Musical Comedy':'commedia musicale','Best Psychological and Love Film':'psicologico e d\'amore'}
SIGLE={x:x+'_c' for x in ('annie','glaad','empire','sxsw','bafta')} # sigle già usate da premi di giochi e fumetti
FILMI={('teenchoice','Miglior film drammatico'),('spirit','Premio Robert Altman (cast e regia)'),('leinwand','Goldene Leinwand (3 milioni di spettatori)'),('pca','Film drammatico preferito')} # tabelle con la sola colonna «vincitore»: è un film, non una persona
GLOBI={'Auntie Mame','Gigi','Some Like It Hot','Porgy and Bess','The Apartment','Song Without End','A Majority of One','West Side Story','That Touch of Mink','The Music Man'} # 1959-63: commedia e musical premiati a parte, in tabelle dove i candidati non si distinguono
BODIL=re.compile(r"^(?:(?:Danish American )?[Aa]ct(?:or|ress)|Cinematographer|Composer|(?:Cinema |Animation |Cartoon )?Directors?(?: and Producer)?|Film Producer|Set Designer|Special Effects Designer|Screenwriters?|Film historian and handbook editor|Former Minister of Finance|Translator|Distributor|Tonmeister) (?=[A-Z])")
def bodil(s): # i premi onorari dei Bodil sono frasi: «Actor Dirch Passer because he…», «Composer X for the music to»
    return BODIL.sub('',re.sub(r"\s*(?:, lifetime ach|, film editor| for | because | from Miracle| headed by |, the silent).*$",'',s)).strip()
def sistema(R):
    out=[]
    for r in R:
        if (r['p'],r['c'])==('globe','Miglior film commedia o musicale') and 1959<=r['y']<=1963 and (r['z'] or r['t'] not in GLOBI): continue
        r=dict(r)
        if (r['p'],r['c']) in FILMI: r['z']=0
        r['t']=re.sub(r'\s*\((?:musica|testo) di .*$','',r['t'])
        if r['p']=='efebo': r['n']='' # sono i titoli dei romanzi, non altri film
        if r['p']=='bodil' and r['c'] in ('Premio alla carriera','Premio speciale'):
            r['c']=r['c'].replace('alla carriera','onorario')
            if r['z']: r['t']=bodil(r['t'])
            else: r['au']=bodil(r['au'])
        if r['p']=='yennenga' and re.match('Silver|Bronze',r['au']): r['c'],r['m']="Stallone d'argento di Yennenga" if r['au'][0]=='S' else 'Stallone di bronzo di Yennenga',0
        r['t']=re.sub(r'\s*\(won the [^()]*\)$|(?<=[a-zà-ÿ])\s+won$','',r['t'])
        r['t']=re.sub(r'\s+',' ',r['t']).strip()
        m=re.match(r"^(.{2,60}?),? (?:regia di|directed by) ([A-Z].*)$",r['t'])
        if m and not r['au'] and not r['z']: r['t'],r['au']=m[1].strip(' ,'),m[2]
        r['t']=re.sub(r'^\((.*)\)$',r'\1',r['t'])
        m=re.match(r"^(.+?)\s*\((Best [^()]*|Drama|Comedy|Thriller[^()]*|Musicals?|Documentary|Documentaries|Crime(?: or Adventure)?(?: Films?)?|Music Films?|Adventure Films?)\)$",r['t'])
        if m: r['t']=m[1]; r['n']='; '.join(x for x in (r['n'],GEN.get(m[2],m[2])) if x)
        if r['c']=='Palm Dog' and re.match(r'(Palm Dog|Special Jury|Underdog|Grand Jury|Fuzzy|Mutt)',r['t']): continue
        m=re.match(r'^([^,:]{4,40}):,\s*(.+)$',r['au']) # «Best Supporting Actor:» è una precisazione sul premio, non un nome
        if m: r['au']=m[2]; r['n']='; '.join(x for x in (r['n'],'' if m[1].lower()=='miglior film' else m[1]) if x)
        r['au']=nomi(r['au'])
        m=re.match(r'^(Bianco e nero|Colori?|Black-and-white|Color)\s*:\s*(.*)$',r['au'],re.I)
        if m: r['au']=m[2]; r['n']='; '.join(x for x in (r['n'],m[1].lower()) if x)
        if r['z']:
            t=re.split(r"\s*,?\s+(?:per|for|pour|por|come|como|as|in recognition|en reconocimiento)\s+(?=l'|il |la |le |lo |i |gli |the |his |her |their |su |sus |tutt|celebr|una |an? |«)|\s*[«“\"(:]|\s+[–—-]\s+",r['t'])[0]
            t=re.sub(r"\s*,?\s*\b(alla memoria|posthumous(ly)?|protagonista del.*)\b.*$",'',t,flags=re.I); t=togli(re.sub(r'^To\s+(?=[A-Z])','',t))
            if not t or NOP.match(t) or not re.match(r'[^a-z]',t) or len(t)>90: continue
            for x in (persone(t) if CARR.search(r['c']) else [t]): out.append({**r,'t':x,'l':r['l'] if x==t else None})
            continue
        r['t']=togli(r['t']) if not re.search(r'[.!?…)]$',r['t']) else re.sub(r'^\s*[•·*]+\s*','',r['t'])
        if not r['t'] or NOP.match(r['t']) and not r['l']: continue
        if r['au'].lower()==r['t'].lower(): r['au']=''
        out.append(r)
    # stessa vittoria su più righe: più persone per lo stesso film, o più film per la stessa persona
    d={}; ord_=[]
    for r in out:
        k=(r['p'],r['y'],r['c'],r['t'].lower(),r['z'])
        if k in d:
            q=d[k]
            if r['au'] and r['au'].lower() not in q['au'].lower(): q['au']=(q['au']+', '+r['au']).strip(', ') if len(q['au'])<160 else q['au']
            q['l']=q['l'] or r['l']; q['m']=max(q['m'],r['m']); continue
        d[k]=r; ord_.append(r)
    PERS=re.compile(r'attor|attric|interpret|regi|fotograf|montag|colonna|costum|scenogr|sceneggiat|esordiente|trucco|acconc|sonoro|soggetto|canzone|giovane',re.I)
    d={}; fin=[]
    for r in ord_:
        k=(r['p'],r['y'],r['c'],r['au'].lower())
        if r['au'] and not r['z'] and PERS.search(r['c']) and k in d:
            q=d[k]; f='«'+r['t']+'»'
            if f in q['n']: continue
            q['n']=q['n']+', '+f if 'anche per' in q['n'] else '; '.join(x for x in (q['n'],'anche per '+f) if x); continue
        d[k]=r; fin.append(r)
    for r in fin:
        if r['p']=='mtv' and r['c'].startswith('Migliore scena'): r['z'],r['l']=0,None # è una scena, col collegamento a un attore o a un luogo
        r['p']=SIGLE.get(r['p'],r['p'])
    return fin
