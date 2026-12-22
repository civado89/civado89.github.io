import json, sys, os
BASE={'Guard':1.6,'Forward':3.6,'Center':4.9}
HEIGHT={}
DOUBT=0.06
def pscore(p):
    m=max(p['sec']/60,1)
    a36=p['ast']/m*36; r36=p['reb']/m*36; t36=p.get('fg3a',0)/m*36; b36=p.get('blk',0)/m*36; o36=p.get('oreb',0)/m*36
    pos=p['pos']; h=p.get('h') or HEIGHT.get(p['id']) or 0
    if pos=='Guard':
        s=1.6+(3.8-a36)*0.14+((h-193)*0.035 if h else 0)
    elif pos=='Center':
        s=4.7+((h-208)*0.02 if h else 0)+(o36-2.5)*0.05-max(0,t36-2)*0.05
    else:
        s=3.6+((h-202)*0.05 if h else 0)+(r36-6.5)*0.06+(o36-1.8)*0.1+b36*0.25-(t36-3)*0.1-max(0,a36-2)*0.05
        if not pos: s=3.2+((h-200)*0.06 if h else 0)+(r36-6)*0.09-(a36-3)*0.12-(t36-3)*0.05
    return max(1,min(5,s))
from itertools import combinations, permutations
def assign(players):
    for p in players: p['ps']=round(pscore(p),2)
    if not players: return
    mg=max(p['gp'] for p in players)
    elig=[p for p in players if p['gp']>=max(2,0.3*mg)] or players
    anygs=any(p['gs'] for p in players)
    mpg=lambda p:p['sec']/p['gp']
    mm=max(mpg(p) for p in elig) or 1
    key=(lambda p:0.6*p['gs']/p['gp']+0.4*p['gs']/mg+0.25*mpg(p)/mm) if anygs else (lambda p:mpg(p)/mm)
    cand=sorted(elig,key=lambda p:-key(p))[:9]
    if anygs: late=lambda p:(p.get('lgs',0)/p['lg']) if p.get('lg') else 0
    else:
        lm=lambda p:(p.get('lsec',0)/p['lgp']) if p.get('lgp') else 0
        lmm=max([lm(p) for p in elig]+[1])
        late=lambda p:lm(p)/lmm
    res=[]
    for comb in combinations(cand,min(5,len(cand))):
        srt=sorted(comb,key=lambda p:p['ps'])
        cost=sum(abs(p['ps']-(i+1)) for i,p in enumerate(srt))
        res.append((sum(key(p) for p in comb)-0.1*cost,sum(late(p) for p in comb),srt))
    B=max(r[0] for r in res)
    # in caso di dubbio (punteggi vicini) vince chi partiva in quintetto nell'ultimo terzo di stagione
    best=max([r for r in res if r[0]>=B-DOUBT],key=lambda r:(r[1],r[0]))
    best=(best[0],ordina(best[2]))
    distribuisci(players,best[1])

def altezza(p): return p.get('h') or HEIGHT.get(p['id']) or 0
# altezza tipica delle colonne (media dei titolari); tra playmaker e guardia non distingue, lì conta chi fa gioco
TIPICA={1:192,2:192,3:200,4:205,5:210}
def fuori_altezza(p,k):
    """Quanto l'altezza è lontana da quella tipica del ruolo k: pesa solo quando due ruoli sono quasi alla pari."""
    h=altezza(p)
    if not h: return 0
    d=TIPICA[k]-h
    if k<=2: d=min(d,0)   # nessun playmaker è troppo basso
    if k==5: d=max(d,0)   # nessun centro è troppo alto
    return 0.04*min(10,abs(d))

def ordina(st):
    """Titolari dal playmaker al centro. A ruoli quasi pari il più alto va nel ruolo più vicino a canestro
    (4 centesimi di ruolo per cm, al massimo 0,3); tra playmaker e guardia solo se non è lui a fare più assist."""
    st=sorted(st,key=lambda p:p['ps']); a36=lambda p:p.get('ast',0)/max(p['sec']/60,1)*36
    for _ in st:
        for i in range(len(st)-1):
            x,y=st[i],st[i+1]
            if not altezza(x) or not altezza(y): continue
            d=altezza(x)-altezza(y)
            if d>0 and y['ps']-x['ps']<min(.3,.04*d) and (i or a36(x)<=a36(y)): st[i],st[i+1]=y,x
    return st

def distribuisci(players,st):
    """Titolari (già in ordine di ruolo) nelle colonne 1-5; gli altri nella colonna del proprio ruolo.
    Chi sta a metà tra due ruoli va dove lo porta l'altezza e dove c'è meno gente, ma nessuno cambia ruolo per riempire una colonna."""
    for i,p in enumerate(st): p['slot']=i+1; p['st']=1
    cnt={k:0 for k in range(1,6)}
    for p in st: cnt[p['slot']]+=1
    for p in sorted([p for p in players if 'slot' not in p],key=lambda p:-p['sec']/p['gp']):
        b=min(range(1,6),key=lambda k:abs(p['ps']-k)+0.12*max(0,cnt[k]-1)+fuori_altezza(p,k))
        p['slot']=b; p['st']=0; cnt[b]+=1

def sistema_corretti(players,fissi):
    """Dopo una correzione manuale (overrides.json) i titolari restano uno per colonna: chi occupava il posto
    prende quello rimasto libero. fissi = id() dei giocatori corretti a mano."""
    st=[p for p in players if p.get('st')]
    if len({p['slot'] for p in st})==len(st): return
    occ={p['slot'] for p in st if id(p) in fissi}
    liberi=[k for k in range(1,6) if k not in occ]
    for p,k in zip(ordina([p for p in st if id(p) not in fissi]),liberi): p['slot']=k

def alts(p):
    return ''.join(str(k) for k in sorted([k for k in range(1,6) if k!=p['slot'] and abs(p['ps']-k)<=0.75],key=lambda k:abs(p['ps']-k))[:2])
