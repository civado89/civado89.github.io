import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comune import dl, oggi
# Carriere giocatori da Wikipedia (en, fallback it): tabelle "Career statistics" / "Statistiche"
import os, re, sys, json, glob, time, subprocess, urllib.parse
import wikitextparser as wtp
H=dl('ucl'); W=H+'/wiki'; os.makedirs(W,exist_ok=True)
def wdmap():
    m={}
    for f in sorted(glob.glob(H+'/wd/sl*.csv')):
        import csv
        for row in list(csv.reader(open(f)))[1:]:
            q,u,en,it=(row+['','',''])[:4]
            if not u: continue
            d=m.setdefault(u,{'q':q.rsplit('/',1)[-1]})
            if en: d['en']=urllib.parse.unquote(en.rsplit('/wiki/',1)[1])
            if it: d['it']=urllib.parse.unquote(it.rsplit('/wiki/',1)[1])
    ex=H+'/wd/extra.json'
    if os.path.exists(ex):
        for u,v in json.load(open(ex)).items():
            if v and u not in m: m[u]=v
    return m
def raw(lang,title,depth=0):
    fn=f'{W}/{lang}_'+re.sub(r'[^\w.-]','_',title)[:150]+'_'+str(abs(hash(title))%10**8 if False else len(title))+'.txt'
    fn=f'{W}/{lang}_'+urllib.parse.quote(title,safe='')[:200]+'.txt'
    if os.path.exists(fn): t=open(fn).read()
    else:
        u=f'https://{lang}.wikipedia.org/w/index.php?title={urllib.parse.quote(title)}&action=raw'
        t=None
        for k in range(5):
            r=subprocess.run(['curl','-s','-m','40','-w','\n%{http_code}',u],capture_output=True,text=True)
            body,_,code=r.stdout.rpartition('\n')
            if code=='200': t=body; break
            if code=='404': t=''; break
            time.sleep(5*(k+1))
        if t is None: return ''
        open(fn,'w').write(t); time.sleep(0.25)
    m=re.match(r'\s*#(REDIRECT|RINVIA)\s*\[\[([^\]|#]+)',t,re.I)
    if m and depth<2: return raw(lang,m.group(2).strip().replace(' ','_'),depth+1)
    return t
def clean(c):
    if c is None: return ''
    c=re.sub(r'<ref[^>]*/>|<ref.*?</ref>','',c,flags=re.S)
    c=re.sub(r'\{\{(efn|refn|ref|sfn|nota|Nota|Efn|cn)[^{}]*(\{\{[^{}]*\}\}[^{}]*)*\}\}','',c,flags=re.I)
    try: s=wtp.parse(c).plain_text()
    except Exception: s=re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]',r'\1',c)
    return re.sub(r'\s+',' ',s.replace('\u200b','')).strip()
def num(s):
    s=s.replace('(','').replace(')','').strip()
    m=re.match(r'^-?\d+',s.replace('–','-'))
    return int(m.group()) if m else None
def cat(h):
    h=h.lower()
    if 'total' in h or 'totale' in h: return 'T'
    if 'other' in h or 'altre' in h or 'altro' in h: return 'O'
    if any(k in h for k in ('continental','europe','uefa','international','champions','continent','coppe continentali','asia','concacaf','libertadores','caf')): return 'E'
    if 'league cup' in h or 'cup' in h or 'coppe nazionali' in h or 'coppa' in h or 'pokal' in h or 'copa' in h or 'coupe' in h or 'taça' in h or 'beker' in h: return 'N'
    if 'league' in h or 'campionato' in h: return 'L'
    return None
def season_key(s):
    m=re.search(r'(\d{4})\s*[–\-/]\s*(\d{2,4})',s)
    if m: return int(m.group(1)),f"{m.group(1)}-{m.group(2)[-2:]}"
    m=re.search(r'(\d{4})',s)
    if m: return int(m.group(1)),m.group(1)
    return None,None
def parse_club_en(tb):
    d=tb.data(span=True)
    if len(d)<3: return None
    h0=[clean(x) for x in d[0]]; h1=[clean(x) for x in d[1]]
    if not any(x.lower().startswith('season') for x in h0+h1): return None
    cols=[]
    for a,b in zip(h0,h1):
        k=cat(a) if a!=b else None
        typ='a' if b.lower().startswith('app') else 'g' if b.lower().startswith('goal') else None
        cols.append((k,typ))
    ci=next(i for i,x in enumerate(h0) if x.lower().startswith('club') or x.lower().startswith('team')) if any(x.lower().startswith(('club','team')) for x in h0) else 0
    si=next(i for i,x in enumerate(h0) if x.lower().startswith('season'))
    di=next((i for i,x in enumerate(h1) if x.lower().startswith('division') or x.lower().startswith('league')),None)
    rows=[]
    for r in d[2:]:
        c=[clean(x) for x in r]
        if len(c)<len(cols): continue
        if 'total' in c[si].lower() or 'total' in c[ci].lower(): continue
        y,lab=season_key(c[si])
        if y is None: continue
        o={'s':lab,'y':y,'c':c[ci],'d':c[di] if di is not None and di<len(c) else ''}
        for (k,typ),v in zip(cols,c):
            if k and typ:
                n=num(v)
                if n is not None: o[k+typ]=o.get(k+typ,0)+n
        rows.append(o)
    return rows or None
def parse_nat_en(tb):
    d=tb.data(span=True)
    if len(d)<2: return None
    h=[clean(x).lower() for x in d[0]]
    if not ('year' in h and any(x.startswith('app') for x in h)): return None
    ti=next((i for i,x in enumerate(h) if 'team' in x),0); yi=h.index('year'); ai=next(i for i,x in enumerate(h) if x.startswith('app')); gi=next((i for i,x in enumerate(h) if x.startswith('goal')),None)
    out=[]
    for r in d[1:]:
        c=[clean(x) for x in r]
        if len(c)<=ai: continue
        if not re.match(r'^\d{4}',c[yi]): continue
        out.append({'t':c[ti],'y':int(c[yi][:4]),'a':num(c[ai]) or 0,'g':(num(c[gi]) or 0) if gi is not None and gi<len(c) else 0})
    return out or None
def en_career(t):
    p=wtp.parse(t); club=None; nat=None
    for s in p.sections:
        ti=(s.title or '').lower()
        if not any(k in ti for k in ('career statistics','club','international','statistics')): continue
        for tb in s.tables:
            try:
                if club is None:
                    x=parse_club_en(tb)
                    if x: club=x; continue
                if nat is None:
                    x=parse_nat_en(tb)
                    if x: nat=x
            except Exception as e: pass
    return club,nat
def club_da_template(c):
    """Nome del club quando la cella non ha un link ma solo template: {{Bandiera|ITA}} {{Calcio Piacenza|N}} -> Piacenza."""
    for n in re.findall(r'\{\{\s*([^|{}]+)',c):
        n=n.strip().replace('_',' ')
        if re.match(r'(?:bandiera|naz\b|simbolo|freccia|small|nowrap|sort|refn?$|nota)',n,re.I): continue
        return re.sub(r'^calcio\s+','',n,flags=re.I)
    return ''
def it_career(t):
    p=wtp.parse(t); club=None
    for s in p.sections:
        ti=(s.title or '').lower()
        if 'presenze e reti nei club' not in ti and 'statistiche' not in ti: continue
        for tb in s.tables:
            try: d=tb.data(span=True)
            except Exception: continue
            if len(d)<3: continue
            h0=[clean(x) for x in d[0]]; h1=[clean(x) for x in d[1]]
            if not any('stagione' in x.lower() for x in h0): continue
            cols=[]
            for a,b in zip(h0,h1):
                k=cat(a); bl=b.lower()
                typ='a' if bl.startswith('pres') else 'g' if bl.startswith('ret') else 'n' if bl.startswith('comp') else None
                cols.append((k,typ))
            si=next(i for i,x in enumerate(h0) if 'stagione' in x.lower()); ci=next((i for i,x in enumerate(h0) if 'squadra' in x.lower()),si+1)
            rows=[]
            for r in d[2:]:
                c=[clean(x) for x in r]
                if len(c)<len(cols) or 'total' in c[si].lower(): continue
                y,lab=season_key(c[si])
                # mezze stagioni («gen.-giu. 2004»): la stagione vera è nel link [[Brescia Calcio 2003-2004|gen.-giu. 2004]]
                m=re.search(r'\[\[[^\]|]*\b(\d{4})[-–/](\d{4}|\d{2})\b[^\]|]*\|',r[si] or '')
                if m and lab and '-' not in lab and int(lab) in (int(m[1]),int(m[1])+1): y,lab=season_key(f'{m[1]}-{m[2]}')
                if y is None: continue
                cn=c[ci] if ci<len(c) else ''
                if not cn and ci<len(r) and r[ci]: cn=club_da_template(r[ci])
                o={'s':lab,'y':y,'c':cn,'d':''}
                for (k,typ),v in zip(cols,c):
                    if not k or not typ: continue
                    if typ=='n':
                        if k=='L' and v: o['d']=v
                        continue
                    n=num(v)
                    if n is not None: o[k+typ]=o.get(k+typ,0)+n
                rows.append(o)
            if rows: club=rows; break
        if club: break
    return club
def career(info):
    out={'src':None,'club':None,'nat':None}
    if info.get('en'):
        t=raw('en',info['en'])
        if t:
            c,n=en_career(t); out.update(club=c,nat=n)
            if c: out['src']='en:'+info['en']
    if not out['club'] and info.get('it'):
        t=raw('it',info['it'])
        if t:
            c=it_career(t)
            if c: out['club']=c; out['src']='it:'+info['it']
    return out
if __name__=='__main__':
    M=wdmap()
    ids=json.load(open(H+'/players.json'))  # lista di uefa id
    part=int(sys.argv[1]) if len(sys.argv)>1 else 0; nparts=int(sys.argv[2]) if len(sys.argv)>2 else 1
    os.makedirs(H+'/car',exist_ok=True)
    for k,u in enumerate(ids):
        if k%nparts!=part: continue
        fn=f'{H}/car/{u}.json'
        info=M.get(u)
        if os.path.exists(fn):
            old=json.load(open(fn))
            if old.get('wd') or not info: continue
        res=career(info) if info else {'src':None,'club':None,'nat':None}
        if info: res['wd']=info['q']
        json.dump(res,open(fn,'w'),ensure_ascii=False)
        if k%200==0: print(k,flush=True)
