from lib import *
import lib
from fu2 import G,lis,own
def tail(w):
    m=re.match(r'^(.*?)\s*\(([^()]*(?:\([^()]*\)[^()]*)?)\)\.?$',w); return (m[1],m[2]) if m and m[1] else (w.strip(' .'),'')
def spagna(ylist,forp):
    def hax(p,y,c,w,main):
        s,ed=tail(w); m=re.match(r'^(.+?),? por (.+)$',s)
        if re.search('Guion|Dibujo',c): 
            if m: add(p,y,c,m[1],'','',None,'es',False,'per '+m[2],True)
            else: add(p,y,c,s,'',ed,None,'es',False,'',True)
        elif re.search('Historia|Portada',c): add(p,y,c,m[1] if m else s,re.sub(r',? en .+$','',m[2]) if m else '',ed,None,'es',main)
        else: add(p,y,c,m[1] if m else s,'','',None,'es',False,'per '+m[2] if m else '',True)
    ylist('haxtur','es','Premio Haxtur',main=lambda c:c=='Mejor Historia Larga',f=hax)
    def bcn(p,y,c,w,main):
        pe=bool(re.search('Autor Rev|Gran Premio|divulg|librer',c)); 
        if pe: add(p,y,c,re.sub(r'\s*\(.*\)','',w).strip(' .'),'','',None,'es',c.startswith('Gran Premio'),'',True); return
        s,a=tail(w); m=re.match(r'^(.+?),? de (?=[A-ZÁÉ])([^()]+)$',s) if not a else None
        if m: s,a=m[1],m[2]
        if re.search('Fanzine|revista',c) : add(p,y,c,s,'',a,None,'es'); return
        k=re.match(r'^(.+?)[.,;] ([^.]+)$',a); add(p,y,c,s,a.replace(' / ',', '),'',None,'es',main)
    ylist('barcelona','es','Salón Internacional del Cómic de Barcelona',skip='Enlaces|Véase|Ref|Edici|película|Histor|Bibl',cat=lambda h:h[-1],main=lambda c:'Mejor Obra de autor' in c,f=bcn)
    for h,li in lis('es','Premio Nacional del Cómic (España)'):
        s=own(li); m=re.match(r'^(20\d\d)\s*[:—–-]\s*(.+)$',s)
        if not m: continue
        w=re.sub(r'\)\. .*$',')',m[2]); s,ed=tail(w); k=re.match(r'^(.+?),? de (?=[A-ZÁÉ])([^()]+?)$',s) 
        ks=[x for x in re.finditer(r',? de (?=[A-ZÁÉ])',s)]
        if ks: t,a=s[:ks[-1].start()],s[ks[-1].end():]
        else: t,a=s,''
        add('nacional',m[1],'Premio Nacional del Cómic',t,a,ed,link(li.find('i')) if li.find('i') else None,'es',True)
    for h,li in lis('es','Premio Nacional de Cómic de Cataluña'):
        m=re.match(r'^(20\d\d)\s*[:—–-]\s*(.+)$',own(li))
        if m:
            k=re.match(r'^(.+?) (?:por|per) (.+)$',m[2])
            if k: add('catalunya',m[1],'Premi Nacional de Còmic',k[2],k[1],'',None,'es',True)
            else: add('catalunya',m[1],'Premi Nacional de Còmic',m[2],'','',None,'es',True,'',True)
    for h,li in lis('es','Premios AACE'):
        m=re.match(r'^(20\d\d)\s*[:—–-]\s*(.+)$',own(li))
        if m and 'Lista' in h[0]: add('aace',m[1],h[-1],m[2],'','',None,'es','carrera' in h[-1] or 'nacional' in h[-1] and 'inter' not in h[-1],'',True)
    for T in tabs(page('es','Premios Carlos Trillo')):
        g=grid(T); H=[x.t for x in g[0]]; i=next((k for k,x in enumerate(H) if x.startswith('Ganador')),None); c=heads(T)[-1]
        if i is None: continue
        seen=set()
        for r in g[1:]:
            if len(r)<=i or not r[i] or not yr(r[0].t) or (r[0].t,r[i].t) in seen: continue
            seen.add((r[0].t,r[i].t))
            s=r[i].t; m=re.match(r'^(.+?)\s*\((?:de )?(.+?)(?: [–-] (.+?))?\)$',s); pe=bool(re.search('uionista|ibujante|olorista|rayectoria|Autor',c)) and not m
            add('trillo',yr(r[0].t),c,m[1] if m else s,m[2] if m else '',(m[3] or '') if m else '',r[i].l,'es',c.startswith('Mejor Obra para público adulto'),'',pe)
    # Eagle
    pg=page('es','Premio Eagle')
    for T in tabs(pg):
        y=yr(heads(T)[-1]); g=grid(T)
        if not y or g[0][0].t[:4]!='Cate': continue
        for r in g[1:]:
            if len(r)<2 or not r[1]: continue
            c=re.sub(r'\s*\(patrocinado.*?\)','',r[0].t); w=r[1].t
            pe=bool(re.search(r'Artist|Writer|Penc|Inker|Editor|Character|Hero|Villain|Colou?rist|Letterer|Newcomer|Roll of Honou?r|Group|Team|Publisher|Company|Supporting|Creator',c)) and not re.search(r'Comic ?book$|Comic Strip|Story|Title',c)
            s,ed=tail(w); m=re.match(r'^(.+?),? by (.+)$',s) or (re.match(r'^(.+?), (.+)$',s) if pe else None)
            mn=bool(re.search(r'^(Favourite|Best) (American )?(Comic ?book|Comic)( \(US\)| \(Dramatic\)|, American| - American)?$|^Favourite Colour Comicbook - American|Favourite American Comicbook|^Favourite American (Colou?r )?Comic(book)?$|Favourite Comic Book \(Dramatic\)|Roll of Honour XX',c))
            if pe: add('eagle',y,c,m[1] if m else s,'','',None,'en',False,'per '+m[2] if m else '',True)
            else: add('eagle',y,c,m[1] if m else s,m[2] if m else '',ed,None,'en',mn)
def brasile():
    X=re.compile(r'Dissert|dissert|Tese|tese|Trabalho de conc|trabalho_de_conc|Pesquisa|evento|exposi|sal[aã]o|site_sobre|livro_te|editora|outras_ling|homenagem|licenciamento|Ponto de vendas|Videogame|Toy|Animação|Desenho animado|Livro (infantil|de ilus)|Suplemento|figurinhas|Site|Blog|Mídia|Produto|Empresa|Maior tiragem|Articulista|Jornalista|Editor$|pandemia|Fã de|Valoriza|Novo projeto',re.I)
    PER=re.compile(r'desenhista|roteirista|colorista|arte-finalista|caricaturista|cartunista|chargista|mestre|contribui|homenag|relev|Ilustrador|Letrista|Arte técnica|editor$|Personagem|Desenhista|Colorista|Especial Hermes|Arte-final|Tradutor|Capista|youtuber|editora_do_ano|editora do ano',re.I)
    def spl(s): # "Titolo, Autore / Editore"
        ed='';m=re.match(r'^(.+?) / ([^/]+)$',s) or re.match(r'^(.+?)\s*\(([^()]+)\)$',s)
        if m: s,ed=m[1],m[2]
        m=re.match(r'^(.+?), (.+)$',s)
        return (m[1],m[2],ed) if m else (s,'',ed)
    def tab(p,T,c,mn):
        g=grid(T)
        if len(g)<2 or not g[0][0] or not g[0][0].t.startswith('Ano'): return
        H=[x.t for x in g[0]]; pe=bool(PER.search(c))
        ix=lambda *k: next((i for i,x in enumerate(H) if any(x.startswith(q) for q in k)),None)
        ia,ie,iw=ix('Autor'),ix('Editora'),ix('Obra(s)')
        if ie==1: ie=None
        for r in g[1:]:
            if len(r)<2 or not r[1] or not yr(r[0].t) or re.match(r'a ser def',r[1].t): continue
            r=r+[None]*(len(H)-len(r)); s=r[1].t; same=lambda i: i is not None and r[i] is not None and r[i] is not r[1]
            if pe:
                if same(iw) and iw!=1: t,n=s,r[iw].t
                else:
                    m=re.match(r'^(.+?), (.+)$',s) if iw is not None or p=='agostini' else None; t,n=(m[1],m[2]) if m else (s,'')
                add(p,yr(r[0].t),c,re.sub(r'\s*/ [^/]+$','',t),'','',None,'pt',mn,'per '+re.sub(r' / [^/]+$','',n) if n else '',True); continue
            if same(ia) or same(ie): t,a,e=s,r[ia].t if same(ia) else '',r[ie].t if same(ie) else ''
            else: t,a,e=spl(s)
            add(p,yr(r[0].t),c,t,a,e,r[1].l if r[1].e.find('i') else None,'pt',mn)
    for f in [l.strip().replace('/','%2F').replace(' ','_')+'.html' for l in open(QUI+'pagine_pt.txt')]:
        m=re.match(r'(Troféu_HQ_Mix_de|Troféu_Angelo_Agostini_de)_(.+)\.html',f)
        if not m or X.search(m[2]): continue
        c=m[2].replace('%2F','/').replace('_',' '); c=c[0].upper()+c[1:]; p='hqmix' if 'HQ' in m[1] else 'agostini'
        mn=c in('Melhor edição especial nacional','Melhor edição especial','Melhor quadrinho')
        for T in tabs(page('pt',f[:-5].replace('%2F','/'))): tab(p,T,c,mn)
    for t,p in(('Lista de ganhadores do Troféu HQ Mix','hqmix'),('Lista de ganhadores do Prêmio Angelo Agostini','agostini')):
        for T in tabs(page('pt',t)):
            c=heads(T)[-1]
            if X.search(c) or 'Medalha' in c or 'Hors' in c: continue
            tab(p,T,c,False)
    for T in tabs(page('pt','Prêmio Jabuti - Histórias em Quadrinhos'))[:1]:
        for r in grid(T)[1:]:
            if re.match('a ser def',r[1].t): continue
            print([x.t[:50]+('*' if x.b else '')+x.bg for x in r[:5]])
