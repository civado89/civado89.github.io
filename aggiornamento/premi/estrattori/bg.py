from lib import *
DE='de'
def rows(lang,title,i): 
    t=tabs(page(lang,title))[i]; return grid(t)
def T(p,lang,title,i,cat,y=0,t=1,au=2,ed=3,win=lambda r:True,main=False,skip=1,catcol=None,catf=None,n=None,persona=False):
    k=0
    for r in rows(lang,title,i)[skip:]:
        if len(r)<=t or not r[y] or not r[t]: continue
        if r[t].t==r[y].t: continue
        if not win(r): continue
        c=cat if catcol is None else (catf(r[catcol].t) if catf else r[catcol].t)
        if c is None: continue
        mm=main(c) if callable(main) else main
        g=lambda j: r[j].t if j is not None and j<len(r) and r[j] else ''
        add(p,yr(r[y].t),c,r[t].t,g(au),g(ed),r[t].l,lang,mm,g(n) if n is not None else '',persona); k+=1
    print(f'{p:14}{cat[:34]:36}{k}')
B=lambda j:(lambda r:r[j].b)
G=lambda j,rx:(lambda r:bool(re.search(rx,r[j].t,re.I)))
# Germania
T('sdj','de','Spiel des Jahres',0,'Spiel des Jahres',t=2,au=3,ed=4,win=G(1,'Gewinner'),main=True)
T('sdj','de','Kennerspiel des Jahres',0,'Kennerspiel des Jahres',t=2,au=3,ed=4,win=G(1,'Gewinner'),main=True)
T('sdj','de','Kinderspiel des Jahres',0,'Kinderspiel des Jahres',t=2,au=3,ed=4,win=B(2))
T('dsp','de','Deutscher Spielepreis',0,'Deutscher Spielepreis',t=2,au=3,ed=4,win=G(1,r'^0*\s*0?1$'),main=True)
T('dsp','de','Deutscher Spielepreis',1,'Deutscher Kinderspielepreis')
T('alacarte','de','À-la-carte-Kartenspielpreis',0,'Miglior gioco di carte',t=2,au=3,ed=4,win=G(1,r'^0*\s*0?1$'),main=True)
T('grafludo','de','Graf Ludo',0,'Grafica, giochi per famiglie',t=2,au=3,ed=4,win=G(1,'Gewinner'),main=True)
T('grafludo','de','Graf Ludo',1,'Grafica, giochi per bambini',t=2,au=3,ed=4,win=G(1,'Gewinner'))
T('innospiel','de','InnoSPIEL',0,'innoSPIEL',t=2,au=3,ed=4,win=G(1,'Gewinner'),main=True)
T('mind','de','MinD-Spielepreis',0,'MinD-Spielepreis',t=2,au=3,ed=4,win=B(2),main=True)
# Austria, Svizzera
OS='Österreichischer Spielepreis/Preisträgerliste'
ts=tabs(page('de',OS))
for i,t in enumerate(ts):
    h=heads(t)[-1]; T('spielderspiele','de',OS,i,h,au=2,ed=4,main=h=='Spiel der Spiele')
T('schweiz','de','Schweizer Spielepreis',0,'Schweizer Spielepreis',t=3,au=4,ed=5,win=G(2,r'^1'),catcol=1,main=lambda c:c=='Familienspiele')
T('sga','de','Swiss Gamers Award',0,'Swiss Gamers Award',t=2,au=3,ed=4,win=G(1,r'^0*1$'),main=True)
T('sga','de','Swiss Gamers Award',1,'Kids / Family',t=2,au=3,ed=4,win=G(1,r'^0*1$'))
T('sga','de','Swiss Gamers Award',2,'Expert',t=2,au=3,ed=4,win=G(1,r'^0*1$'))
# Francia
AD='Liste der Nominierten und Träger des Preises As d’Or – Jeu de l’Année'
T('asdor','de','Liste der Träger des Preises As d’Or',0,'As d’Or (1988-2002)',catcol=4,main=lambda c:c.startswith('Super'))
T('asdor','de','Liste der Träger des Preises As d’Or',1,'As d’Or (2003-2004)',win=B(1),main=True)
T('asdor','de',AD,0,"As d’Or - Jeu de l’Année",t=2,au=3,ed=4,catcol=1,catf=lambda c:None if re.search('nomin',c,re.I) else c,main=lambda c:bool(re.fullmatch(r"As d.Or\s*[–-]?\s*Jeu de l.Année|As d.Or",c,re.I)))
T('trictrac','fr',"Tric Trac d'or",0,"Tric Trac d’or",t=2,au=3,ed=5,catcol=1,catf=lambda c:'Tric Trac d’or' if re.fullmatch(r"Tric Trac d.or",c,re.I) else (None if re.search("argent|bronze",c) else c),main=lambda c:c=='Tric Trac d’or')
T('double6','fr','Prix du public du jeu de Saint-Herblain - Double 6',0,'Double 6',ed=4,main=True)
# altri paesi
for i,c in enumerate(['Barnespill (bambini)','Familiespill (famiglie)','Quiz e party']): T('aretsspill','de','Årets Spill',i,c,t=2,au=3,ed=4,win=B(2),main=i==1)
T('aretsspill','de','Årets Spill',3,'Strategispill (strategia)',t=2,au=3,ed=4,win=B(2))
for i,c in enumerate(['Familjespel (famiglie)','Barnspel (bambini)','Vuxenspel (adulti)','Årets bästa nyhet (novità)','Årets huvudbry (rompicapo)','Årets partyspel (party)']): T('aretsspel','de','Årets Spel',i,c,ed=None,main=i==0)
for i,c in enumerate(['Vuoden perhepeli (famiglie)','Vuoden lastenpeli (bambini)','Vuoden strategiapeli (strategia)','Vuoden partypeli (party)']): T('vuoden','fi','Vuoden peli',i,c,skip=2,main=i==0)
for i,c in enumerate(['Nederlandse Spellenprijs','Familie','Kenner','Expert']): T('nsp','de','Niederländischer Spielepreis',i,c,t=2,au=3,ed=4,win=B(2),main=i in(0,3))
T('jda','de','Juego del Año',0,'Juego del Año',t=2,au=3,ed=4,win=B(2),main=True)
T('jda','de','Juego del Año',1,'Juego del Año Infantil',t=2,au=3,ed=4,win=B(2))
T('jogo','de','Jogo do Ano',0,'Jogo do Ano',ed=None,main=True)
T('gra','pl','Gra Roku',0,'Gra Roku (1985-1993)',y=0,t=1,main=True)
T('gra','pl','Gra Roku',1,'Gra Roku',t=2,au=3,ed=4,catcol=1,catf=lambda c:re.sub(r'\s*(19|20)\d\d.*','',c),main=lambda c:c=='Gra Roku')
for i,c in enumerate(['Miglior gioco internazionale','Miglior gioco per bambini','Miglior gioco australiano']): T('bga','de','Boardgames Australia Awards',i,c,t=2,au=3,ed=4,win=B(2),main=i==0)
T('gda','it',"Gioco dell'Anno",0,"Gioco dell’Anno",main=True)
T('gda','it',"Gioco dell'Anno",1,"Gioco dell’Anno",t=2,au=3,ed=4,win=G(1,'^V'),main=True)
T('gdr','it',"Gioco dell'Anno",2,"Gioco di Ruolo dell’Anno",t=2,au=3,ed=4,win=G(1,'^V'),main=True)
for i in range(4): T('bos','it','Best of Show',i,'Best of Show',t=2,au=3,ed=4,catcol=1,main=lambda c:bool(re.fullmatch('Best of Show|Best of the Best|Miglior gioco tradotto|Miglior gioco (di|da) (società|tavolo)|Side Award.*|Best of Show - Gioco dell.anno',c,re.I)))
T('bos','it','Best of Show',4,'Premio speciale alla carriera',au=None,ed=None,persona=True)
T('jbp','fr','Japan Boardgame Prize',0,'Japan Boardgame Prize',t=2,au=3,ed=4,catcol=1,main=lambda c:'étranger' in c)
# internazionali / USA
KA={}
T('iga','de','International Gamers Award',0,'International Gamers Award',t=3,au=4,ed=5,win=B(3),catcol=1,main=lambda c:c in('GS-MP','GS') )
T('mca','de','Meeples’ Choice Award',0,'Meeples’ Choice Award',ed=None,main=True)
T('mensa','de','Mensa Select Games',0,'Mensa Select',t=2,au=3,ed=4,main=True)
T('djones','de','Diana Jones Award',0,'Diana Jones Award',au=2,ed=None,win=B(1),main=True)
T('games100','de','Games Magazine',0,'Games 100',t=2,au=3,ed=4,catcol=1,main=lambda c:c=='Game of the Year')
T('games100v','de','Games Magazine',1,'Games 100 Electronic',t=2,au=None,ed=3,catcol=1,main=lambda c:c=='Game of the Year')
for P in ['Brettspiele','Kartenspiele','Rollenspiele']:
    for i,t in enumerate(tabs(page('de','Origins Award/'+P))):
        h=heads(t)[-1]; r0=[c.t for c in grid(t)[0]]
        if 'Preis' in r0: T('origins','de','Origins Award/'+P,i,h,t=2,au=3,ed=4,catcol=1)
        else: T('origins','de','Origins Award/'+P,i,h)
json.dump(R,open(CART+'r_bg.json','w'),ensure_ascii=False)
