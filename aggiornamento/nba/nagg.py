import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl, oggi
import os,re,json,sys,glob,html
from collections import Counter,defaultdict
from bs4 import BeautifulSoup, Comment
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import slots
R=dl('nba','raw')
FR={'SEA':'OKC','NJN':'BRK','VAN':'MEM','NOH':'NOP','NOK':'NOP','CHA':'CHO','CHH':'CHO'}
fr=lambda c:FR.get(c,c)
def rd(u):
    f=R+'/'+u.replace('/','_')
    return open(f,errors='replace').read() if os.path.exists(f) else ''
def soup(s):
    s=s.replace('<!--','').replace('-->','')
    return BeautifulSoup(s,'lxml')
def rows(sp,tid):
    t=sp.find('table',id=tid)
    if not t or not t.tbody: return []
    out=[]
    for tr in [x for tb in t.find_all('tbody') for x in tb.find_all('tr')]:
        if 'thead' in (tr.get('class') or []): continue
        d={}
        for c in tr.find_all(['th','td']):
            k=c.get('data-stat')
            if not k: continue
            d[k]=c.get_text(strip=True); 
            if c.get('csk') is not None: d[k+'_csk']=c['csk']
            if c.get('data-append-csv'): d['pid']=c['data-append-csv']
            a=c.find('a')
            if a and a.get('href','').startswith('/players/') and 'pid' not in d: d['pid']=a['href'].split('/')[-1][:-5]
        out.append(d)
    return out
num=lambda x:float(x) if x not in (None,'') else 0.0
POSV={'PG':1,'SG':2,'SF':3,'PF':4,'C':5,'G':1.5,'F':3.5,'GF':2.5,'FC':4.5}
def posval(s):
    v=[POSV[x] for x in s.split('-') if x in POSV]
    return sum(v)/len(v) if v else 3
def pscore(p):
    if p.get('pbp'): return p['pbp']
    return p['posv']
slots.pscore=pscore
_ov=os.path.join(os.path.dirname(os.path.abspath(__file__)),'overrides.json')
OV=json.load(open(_ov)) if os.path.exists(_ov) else {}
def team(y,tc):
    sp=soup(rd(f'teams/{tc}/{y}.html'))
    h1=sp.find('h1'); name=h1.find_all('span')[1].get_text(strip=True) if h1 else tc
    coaches=[]
    for p in sp.find_all('p'):
        st=p.find('strong')
        if st and st.get_text(strip=True).startswith('Coach'):
            for a in p.find_all('a'):
                m=re.match(r'\s*\((\d+)-(\d+)\)',a.next_sibling or '')
                coaches.append([a.get_text(strip=True),int(m.group(1))+int(m.group(2)) if m else None])
            break
    ros={r['pid']:r for r in rows(sp,'roster') if r.get('pid')}
    tot={r['pid']:r for r in rows(sp,'totals_stats') if r.get('pid')}
    post={r['pid']:r for r in rows(sp,'totals_stats_post') if r.get('pid')}
    pbp={r['pid']:r for r in rows(sp,'pbp_stats') if r.get('pid')}
    to=rows(sp,'team_and_opponent'); pf=pa=None
    for r in to:
        lab=r.get('player') or r.get('name_display') or ''
        if lab=='Team' and pf is None: pf=int(num(r.get('pts')))
        if lab=='Opponent' and pa is None: pa=int(num(r.get('opp_pts') or r.get('pts')))
    logo=re.search(r'src="(https://cdn\.ssref\.net/req/\d+/tlogo/bbr/[A-Z]+-\d+\.png)"',str(sp))
    # starts page
    ss=soup(rd(f'teams/{tc}/{y}_start.html'))
    games=[]
    for r in (ss.find('table',id='starting_lineups_po0') or ss).find_all('tr'):
        d=r.find(attrs={'data-stat':'date_game'}); g=r.find(attrs={'data-stat':'game_starters'})
        if d and g and re.match(r'\d{4}-',d.get('csk') or d.get_text(strip=True)): games.append((d.get('csk') or d.get_text(strip=True),[a['href'].split('/')[-1][:-5] for a in g.find_all('a')]))
    n=len(games); late=games[n-max(1,round(n/3)):] if n else []
    lgs=Counter(p for _,st in late for p in st)
    P=[]
    for pid,r in tot.items():
        q=post.get(pid,{})
        g=int(num(r.get('games')))+int(num(q.get('games')))
        if not g: continue
        f=lambda k:num(r.get(k))+num(q.get(k))
        ro=ros.get(pid,{}); pb=pbp.get(pid)
        pbv=None
        if pb:
            pc=[num((pb.get(f'pct_{k}') or '0').rstrip('%')) for k in range(1,6)]
            if sum(pc)>0: pbv=sum((k+1)*v for k,v in enumerate(pc))/sum(pc)
        pos=ro.get('pos') or r.get('pos') or ''
        ht=round(num(ro.get('height_csk'))*2.54) if ro.get('height_csk') else 0
        bd=ro.get('birth_date_csk') or ''
        nat=(ro.get('flag') or '')[-2:].upper()
        p={'id':pid,'n':r.get('name_display') or r.get('player') or ro.get('player'),'gp':g,'gs':int(f('games_started')),'sec':f('mp')*60,
           'pts':f('pts'),'reb':f('trb'),'ast':f('ast'),'fg3m':f('fg3'),'fg3a':f('fg3a'),
           'eff':f('pts')+f('trb')+f('ast')+f('stl')+f('blk')-(f('fga')-f('fg'))-(f('fta')-f('ft'))-f('tov'),
           'pbp':pbv,'posv':posval(pos),'bpos':pos,'h':ht,'nat':nat,'by':bd[:4],'no':ro.get('number',''),
           'lgs':lgs.get(pid,0),'lg':len(late)}
        if p['sec']<=0: p['sec']=1
        def ph(x):
            g=int(num(x.get('games')))
            if not g: return None
            h=lambda k:num(x.get(k))
            e=h('pts')+h('trb')+h('ast')+h('stl')+h('blk')-(h('fga')-h('fg'))-(h('fta')-h('ft'))-h('tov')
            return [g,int(h('games_started')),round(h('mp')/g,1),round(h('pts')/g,1),round(h('trb')/g,1),round(h('ast')/g,1),round(e/g,1),round(h('fg3')/h('fg3a')*100) if h('fg3a')>=10 else None]
        p['ph']={'RS':ph(r),'PO':ph(q)}
        P.append(p)
    return {'name':name,'co':coaches,'P':P,'pf':pf,'pa':pa,'logo':logo.group(1) if logo else None,'games':games}
def finals_done(tb):
    # stagione chiusa quando nel tabellone c'è una serie di Finals con 4 vittorie
    if not tb: return False
    for tr in tb.find_all('tr'):
        st=tr.find('strong')
        if st and st.get_text(strip=True)=='Finals' and re.search(r'\(4-\d\)',tr.get_text()): return True
    return False
def stage_key(s):
    s=s.lower()
    if s=='finals': return 'F'
    if 'conference finals' in s: return 'CF'
    if 'semifinals' in s: return 'CS'
    if 'first round' in s: return 'R1'
    return s
MON={m:i+1 for i,m in enumerate('January February March April May June July August September October November December'.split())}
def tx(y,name2c,first,last):
    t=rd(f'leagues/NBA_{y}_transactions.html')
    out=[]  # (date, tc, pid, 'a'|'d')
    for li in re.findall(r'<li><span>(.*?)</span>(.*?)</li>',t,re.S):
        m=re.match(r'(\w+) (\d+), (\d+)',li[0])
        if not m or m.group(1) not in MON: continue
        d=f'{int(m.group(3)):04d}-{MON[m.group(1)]:02d}-{int(m.group(2)):02d}'
        if not (first<d<=last): continue
        for p in re.findall(r'<p>(.*?)</p>',li[1],re.S):
            p=re.sub(r'\([^()]*?later selected\)','',p)
            for cl in p.split(';'):
                if ' traded ' in cl:
                    fm=re.search(r'data-attr-from="(\w+)"',cl); tm=re.search(r'data-attr-to="(\w+)"',cl)
                    if not fm or not tm: continue
                    i=cl.find(' traded '); j=cl.find('data-attr-to='); k=cl.find(' for ',j)
                    a_part=cl[i:j]; b_part=cl[k:] if k>0 else ''
                    for pid in re.findall(r'/players/\w/(\w+)\.html',a_part): out+=[(d,fm.group(1),pid,'d'),(d,tm.group(1),pid,'a')]
                    for pid in re.findall(r'/players/\w/(\w+)\.html',b_part): out+=[(d,tm.group(1),pid,'d'),(d,fm.group(1),pid,'a')]
                else:
                    pids=re.findall(r'/players/\w/(\w+)\.html',cl)
                    tm=re.search(r'data-attr-to="(\w+)"',cl); fm=re.search(r'data-attr-from="(\w+)"',cl)
                    if re.search(r' (signed|claimed|converted)',cl) and tm:
                        for pid in pids: out.append((d,tm.group(1),pid,'a'))
                    if fm and re.search(r' (waived|released|claimed|suspended)',cl):
                        if ' suspended' in cl: continue
                        for pid in pids: out.append((d,fm.group(1),pid,'d'))
    return out
_pi=os.path.join(dl('nba'),'playin_names.json')
WIKI=json.load(open(_pi)) if os.path.exists(_pi) else {}
CUP=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cup.json')))
def season(y):
    lg=soup(rd(f'leagues/NBA_{y}.html'))
    name2c={}; std=[]
    for conf in 'EW':
        rr=[]
        tb=lg.find('table',id=f'confs_standings_{conf}')
        srt=False
        if not tb: tb=lg.find('table',id=f'divs_standings_{conf}'); srt=True
        if not tb: continue
        for tr in tb.tbody.find_all('tr'):
            a=tr.find('a')
            if not a: continue
            c=re.search(r'/teams/(\w+)/',a['href']).group(1); name2c[a.get_text(strip=True)]=c
            w=int(tr.find(attrs={'data-stat':'wins'}).get_text()); l=int(tr.find(attrs={'data-stat':'losses'}).get_text())
            rr.append([c,w,l])
        if srt: rr.sort(key=lambda x:-x[1]/(x[1]+x[2]))
        std.append(['Est' if conf=='E' else 'Ovest',rr])
    codes=[c for _,rr in std for c,_,_ in rr]
    TM={c:team(y,c) for c in codes}
    res={'rs':[]}
    for g,rr in std:
        res['rs'].append([g,[[fr(c),w,l,TM[c]['pf'],TM[c]['pa'],k+1] for k,(c,w,l) in enumerate(rr)]])
    NOTE={1999:"Stagione ridotta a 50 gare per il lockout (inizio a febbraio 1999); primo turno playoff al meglio di 5.",2012:"Stagione ridotta a 66 gare per il lockout (inizio il 25 dicembre 2011).",2020:"Stagione sospesa l'11 marzo 2020 per la pandemia e conclusa nella bolla di Orlando: 22 squadre, 8 gare di 'seeding' (comprese nel record), spareggio per l'8° posto a Ovest e playoff senza fattore campo reale.",2021:"Stagione ridotta a 72 gare; primo anno del play-in tournament."}
    if y in NOTE: res['note']=NOTE[y]
    if y<=2002: res['note']=(res.get('note','')+' Fino al 2002 il primo turno playoff era al meglio di 5 gare.').strip() if y!=1999 else res['note']
    r={c:'RS' for c in codes}
    ps=soup(rd(f'playoffs/NBA_{y}.html')); tb=ps.find('table',id='all_playoffs')
    live=not finals_done(tb)
    if live: res['note']=(res.get('note','')+f' Stagione in corso: dati aggiornati al {oggi()}.').strip()
    if tb:
        ser=[]; cur=None
        for tr in tb.find_all('tr',recursive=True):
            st=tr.find('strong')
            if st and 'toggleable' not in (tr.get('class') or []) and tr.find_parent('tr') is None:
                tds=tr.find_all('td',recursive=False)
                if len(tds)<2: continue
                a=tds[1].find_all('a'); m=re.search(r'\((\d+)-(\d+)\)',tds[1].get_text())
                w=re.search(r'/teams/(\w+)/',a[0]['href']).group(1); l=re.search(r'/teams/(\w+)/',a[1]['href']).group(1)
                if not m: cur=None; continue
                cur=[stage_key(st.get_text(strip=True)),w,int(m.group(1)),l,int(m.group(2)),[],w]; ser.append(cur); continue
            if cur and tr.find_parent('tr') is not None:
                tds=[x.get_text(strip=True) for x in tr.find_all('td')]
                if len(tds)>=6 and tds[0].startswith('Game'):
                    aw=name2c.get(tds[2]); hm=name2c.get(tds[4].lstrip('@').strip())
                    if aw and hm and tds[3] and tds[5]: cur[5].append([tds[0].replace('Game ','G'),hm,int(tds[5]),aw,int(tds[3])])
        order={'R1':0,'CS':1,'CF':2,'F':3}
        rank={'R1':'R1','CS':'CS','CF':'CF','F':'F'}
        for s in sorted(ser,key=lambda s:order.get(s[0],9)):
            r[s[3]]=rank[s[0]]
            if s[0]=='F': r[s[1]]='C'
            # top seed first: home team of game 1
            if s[5] and s[5][0][1]!=s[1]: s[1],s[2],s[3],s[4]=s[3],s[4],s[1],s[2]
            s[1]=fr(s[1]); s[3]=fr(s[3]); s[6]=fr(s[6])
            for g in s[5]: g[1]=fr(g[1]); g[3]=fr(g[3])
        res['po']=sorted(ser,key=lambda s:order.get(s[0],9))
        pi=WIKI.get(str(y))
        if pi:
            pi=[[g[0],name2c[g[1]],g[2],name2c[g[3]],g[4]] for g in pi]
            res['pi']=[[g[0],fr(g[1]),g[2],fr(g[3]),g[4]] for g in pi]
            for g in pi:
                for c in (g[1],g[3]):
                    if r.get(c)=='RS': r[c]='PI'
    T=[]
    for c in codes:
        t=TM[c]
        slots.assign(t['P'])
        for p in t['P']:
            k=f"N{y}/{fr(c)}/{p['n']}"
            if k in OV: p['slot']=OV[k]; p['ovr']=1
        slots.sistema_corretti(t['P'],{id(p) for p in t['P'] if p.get('ovr')})
        T.append((c,t))
    # movements
    allg=[d for _,t in T for d,_ in t['games']]
    first=min(allg) if allg else f'{y-1}-10-01'; last=max(allg) if allg else f'{y}-04-30'
    TX=tx(y,name2c,first,last)
    out=[]
    for c,t in T:
        dates=[d for d,_ in t['games']]; n=len(dates)
        onteam={p['id']:p for p in t['P']}
        A={};D={}
        for d,tc,pid,k in TX:
            if tc!=c or pid not in onteam: continue
            before=sum(1 for x in dates if x<d); after=n-before
            if k=='a' and before>=0.1*n and before>0: A.setdefault(pid,d)
            if k=='d' and after>=0.1*n and after>0: D[pid]=d
        mv={'a':[[p,onteam[p]['n'],d,onteam[p]['gp']] for p,d in sorted(A.items(),key=lambda x:x[1])],'d':[[p,onteam[p]['n'],d,onteam[p]['gp']] for p,d in sorted(D.items(),key=lambda x:x[1])],'c':[]}
        gi=0
        for nm,g in t['co']:
            fd=dates[gi] if gi<n and gi>0 else None
            gi+=g or 0
            td=dates[gi-1] if g is not None and gi<n else None
            mv['c'].append([nm,fd,td])
        if len(t['co'])==1: mv['c']=[[t['co'][0][0],None,None]]
        w,l=next((x[1],x[2]) for _,rr in std for x in rr if x[0]==c)
        PH={}
        for k in ('RS','PO'):
            rows_=[[i]+p['ph'][k] for i,p in enumerate(t['P']) if p['ph'][k]]
            if not rows_: continue
            if k=='RS': pw,pl=w,l
            else:
                pw=pl=0
                for x in res.get('po',[]):
                    for g in x[5]:
                        if fr(c) in (g[1],g[3]):
                            mine=g[2] if g[1]==fr(c) else g[4]; oth=g[4] if g[1]==fr(c) else g[2]
                            if mine>oth: pw+=1
                            else: pl+=1
            PH[k]={'w':pw,'l':pl,'p':rows_}
        out.append({'ph':PH,'c':fr(c),'n':t['name'],'w':w,'l':l,'r':'' if live else r[c],'co':[x[0] for x in t['co']],'p':[pack(p) for p in t['P']],'mv':mv,'cup':1 if CUP.get(str(y))==fr(c) else 0,'_logo':t['logo']})
    return {'c':f'N{y}','l':f'{y-1}-{str(y)[2:]}','live':live,'src':'bbr','comp':'','t':out,'res':res,
            'mvnote':("Stagione in corso: l'elenco delle transazioni di Basketball-Reference può essere ancora incompleto (alcuni scambi compaiono in ritardo), quindi arrivi e partenze possono essere parziali. " if live else '')+"Arrivi e partenze: transazioni ufficiali (scambi, firme, tagli) a stagione in corso, contati solo se il giocatore ha saltato almeno il 10% delle gare prima di arrivare o dopo essere partito. Allenatori: date ricavate dal record di ciascun allenatore in regular season."}
def pack(p):
    gp=p['gp']
    return [p['id'],p['n'],{'P':'G','S':'G','G':'G','F':'F','C':'C'}.get((p['bpos'] or ' ')[0],'') if p['bpos'][:2] not in ('SF','PF') else 'F',p['h'],p['nat'],p['by'],p['no'],gp,p['gs'],
        round(p['sec']/60/gp,1),round(p['pts']/gp,1),round(p['reb']/gp,1),round(p['ast']/gp,1),round(p['eff']/gp,1),
        round(p['fg3m']/p['fg3a']*100) if p['fg3a']>=10 else None,p['slot'],p['st'],p['ps'],slots.alts(p),p['bpos']]
if __name__=='__main__':
    ys=[int(a) for a in sys.argv[1:]] or range(1998,2028)
    for y in ys:
        s=season(y)
        json.dump(s,open(os.path.join(dl('nba'),f's{y}.json'),'w'),ensure_ascii=False)
        print(y,len(s['t']),flush=True)
