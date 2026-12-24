from gen import *
E_='en'
def hc(x,H,G):
    if G(x,'c') is not None and G(x,'c').t: return G(x,'c').t
    for h in reversed(H):
        if not re.fullmatch(r'(19|20)\d\ds?.*|\d{4}.*|Winners|Recipients|Award winners',h): return re.sub(r'\s*\([^)]*\d{4}[^)]*\)','',h)
    return 'Premio'
PRIMA=lambda s:s.split('\n')[0]
def tcat(name,m=True): return name
T('booker',E_,'List of winners and nominated authors of the Booker Prize','Booker Prize',win='res',cols=dict(e=4,r=1))
T('intbooker',E_,'International Booker Prize','International Booker Prize',prima=True)
T('intbooker',E_,'International Booker Prize','Premio all’autore (2005-2015)',ti=[0],z=True,win='all')
T('dublin',E_,'International Dublin Literary Award','Dublin Literary Award',win='res',prima=True)
for p,t,c,m in (('Fiction','Fiction','Narrativa',True),('General Nonfiction','General Nonfiction','Saggistica',True),('Biography','Biography','Biografia',True),('History','History','Storia',True),('Poetry','Poetry','Poesia',True),('Drama','Drama','Teatro',True),('Memoir or Autobiography','Memoir','Memorie e autobiografia',True)):
    T('pulitzerlibri',E_,f'Pulitzer Prize for {p}',c,m=m)
T('nba',E_,'List of winners of the National Book Award',lambda x,H,G:H[-1])
for c,i in (('Fiction','Narrativa'),('Nonfiction','Saggistica'),('General Nonfiction','Saggistica'),('Biography','Biografia'),('Criticism','Critica'),('Memoir and Autobiography','Memorie e autobiografia'),('Poetry','Poesia')):
    T('nbcc',E_,f'National Book Critics Circle Award for {c}',i)
T('penfaulkner',E_,'PEN/Faulkner Award for Fiction','Narrativa')
T('penhemingway',E_,'PEN/Hemingway Award','Opera prima')
T('newbery',E_,'Newbery Medal','Newbery Medal'); T('caldecott',E_,'Caldecott Medal','Caldecott Medal',ti=[0],cols=dict(a=1))
T('printz',E_,'Michael L. Printz Award','Printz Award')
T('goodreads',E_,'Goodreads Choice Awards',None,win='all')
T('carnegieala',E_,'Andrew Carnegie Medals for Excellence in Fiction and Nonfiction',hc,cols=dict(r=3))
T('kirkus',E_,'Kirkus Prize',lambda x,H,G:(G(x,'c').t if G(x,'c') else H[-1]))
T('latimes',E_,'Los Angeles Times Book Prize',hc)
T('womens',E_,"List of Women's Prize for Fiction winners",'Narrativa'); T('womens',E_,"Women's Prize for Non-Fiction",'Saggistica')
T('baillie',E_,'Baillie Gifford Prize','Saggistica')
J_={1:'Narrativa',2:'Biografia',3:'Teatro'}
COMB('jtb',E_,'James Tait Black Memorial Prize',{1:'Narrativa',2:'Biografia'},ti=[0],m=lambda c:c=='Narrativa'); COMB('jtb',E_,'James Tait Black Memorial Prize',J_,ti=[1,2,3],win='col',m=lambda c:c=='Narrativa')
C_={1:'Romanzo',2:'Opera prima',3:'Ragazzi',4:'Poesia',5:'Biografia',6:'Racconto'}
COMB('costa',E_,'Costa Book Awards',C_,sep=1,m=lambda c:c not in('Racconto',))
T('waterstones',E_,'Waterstones Book of the Year','Waterstones Book of the Year')
T('rita',E_,'RITA Award',None,cols=dict(c=1,t=3,a=4))
for H,e in blocchi(page(E_,'The New York Times Book Review')):
    if e.name=='li' and H and re.fullmatch(r'(19|20)\d\d',H[-1]):
        s=one(e); m=re.match(r'^(.+?), (.+)$',s)
        if s.startswith('Beowulf'): add('nyt10',2000,'10 Best Books','Beowulf','Seamus Heaney (traduzione)','','Beowulf (Heaney translation)','en',True)
        elif m: add('nyt10',int(H[-1]),'10 Best Books',m[2],m[1],'',lkk(e,m[2]),'en',True)
esito('nyt10','NYT',[r for r in lib.R if r['p']=='nyt10'])

T('carnegie',E_,'Carnegie Medal (literary award)','Carnegie Medal',ti=[0]); T('greenaway',E_,'Kate Greenaway Medal','Greenaway Medal',ti=[0],cols=dict(a=1,e=4),note=lambda x,G:('testo di '+x[3].t if x[3] is not None and re.search('[A-Za-z]',x[3].t) else ''))
T('orwell',E_,'Orwell Prize',hc); T('scott',E_,'Walter Scott Prize','Romanzo storico'); T('goldsmiths',E_,'Goldsmiths Prize','Goldsmiths Prize')
for a,b in (('Novel','Romanzo'),('Novella','Romanzo breve (novella)'),('Novelette','Racconto lungo (novelette)'),('Short Story','Racconto'),('Series','Serie')): T('hugolibri',E_,f'Hugo Award for Best {a}',b,m=(a=='Novel'),sel=None)
T('lodestar',E_,'Lodestar Award for Best Young Adult Book','Ragazzi')
for a,b in (('Novel','Romanzo'),('Novella','Romanzo breve (novella)'),('Novelette','Racconto lungo (novelette)'),('Short Story','Racconto')): T('nebula',E_,f'Nebula Award for Best {a}',b,m=(a=='Novel'))
for a,b in (('Science Fiction Novel','Romanzo di fantascienza'),('Fantasy Novel','Romanzo fantasy'),('First Novel','Opera prima'),('Horror Novel','Romanzo horror'),('Young Adult Book','Ragazzi')): T('locus',E_,f'Locus Award for Best {a}',b,m=a.split()[0] in('Science','Fantasy'))
T('wfa',E_,'World Fantasy Award—Novel','Romanzo'); T('clarke',E_,'Arthur C. Clarke Award','Romanzo di fantascienza'); T('bsfa',E_,'BSFA Award for Best Novel','Romanzo'); T('pkd',E_,'Philip K. Dick Award','Philip K. Dick Award')
T('stokerlibri',E_,'Bram Stoker Award for Novel','Romanzo'); T('edgar',E_,'Edgar Allan Poe Award for Best Novel','Romanzo'); T('dagger',E_,'CWA Gold Dagger','Gold Dagger',ti=range(8)); T('steel',E_,'Ian Fleming Steel Dagger','Steel Dagger')
T('anthony',E_,'Anthony Awards',hc); T('agatha',E_,'Agatha Award',hc); T('theakston',E_,"Theakston's Old Peculier Crime Novel of the Year Award",'Romanzo'); T('macavity',E_,'Macavity Awards',hc,m=lambda c:'Mystery Novel' in c); T('barry',E_,'Barry Award (for crime novels)',hc)
T('campbell',E_,'John W. Campbell Memorial Award for Best Science Fiction Novel','Romanzo di fantascienza'); T('dragonlibri',E_,'Dragon Awards',hc)
T('mythopoeic',E_,'Mythopoeic Awards',hc); T('prometheus',E_,'Prometheus Award','Romanzo'); T('otherwise',E_,'Otherwise Award','Otherwise Award')
T('desmond',E_,'Desmond Elliott Prize','Opera prima'); T('dylan',E_,'Dylan Thomas Prize','Dylan Thomas Prize'); T('ondaatje',E_,'Ondaatje Prize','Ondaatje Prize'); T('encore',E_,'Encore Award','Opera seconda')
T('eliot',E_,'T. S. Eliot Prize','Poesia'); T('griffin',E_,'Griffin Poetry Prize',lambda x,H,G:G(x,'c').t if G(x,'c') else H[-1]); T('forward',E_,'Forward Prizes for Poetry',hc)
T('guardian',E_,"Guardian Children's Fiction Prize",'Ragazzi'); T('smarties',E_,'Nestlé Smarties Book Prize',None)
for r in lib.R:
    if r['p'] in('jtb',) : r['t']=re.sub(r'\s*\((?!\d)[^()]*\)$','',r['t'])
togli(lambda r:'Prize withheld' in r['t'] or 'award date is' in r['t'] or r['c'] in('Motion Picture','Television series','Television Series','Cover Art') or r['p']=='dragonlibri' and not re.search('Novel$',r['c']) or r['p']=='dragonlibri' and 'Graphic' in r['c'] or r['p']=='latimes' and 'Graphic' in r['c'] and 0 or r['c'] in('Movie','Blog category') or r['p']=='anthony' and re.search('Movie|TV|Website|Fanzine|Magazine|Podcast|Short Story Collection/x',r['c']) or r['p']=='barry' and 'Decade' in r['c'])
if __name__=='__main__': fine('r_li2.json')
