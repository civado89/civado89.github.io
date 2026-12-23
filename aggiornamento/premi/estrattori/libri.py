# pulizia dei premi letterari: r_li1-4.json -> r_libri.json
import json,re,sys
from scarica import CART
from collections import Counter,defaultdict
A=[]
for i in (1,2,3,4): A+=json.load(open(f'{CART}r_li{i}.json'))
SC=re.compile(r'\s*[\(\[（][^()\[\]（）]*[\u0370-\u05ff\u0600-\u06ff\u0e00-\u0e7f\u1100-\u11ff\u3040-\u9fff\uac00-\ud7ff][^()\[\]（）]*[\)\]）]')
ANNI=re.compile(r'\s*\((?:b\. ?|born |n\. ?|né en |\* ?)?(?:\w+ )?\d{4}\s*(?:[–—-]\s*(?:\d{4})?)?\)')
NO=re.compile(r"^\W*(no award|not award|no prize|no winner|inget\b|ingen\b|ej utdelad|non (attribu|assegn|décern|remis)|nicht (vergeben|verliehen)|keine? (preis|verleih|vergabe)|desierto|se declar|declarado|no se (convoc|otorg|conced)|não (houve|atrib)|ei jaettu|niet uitgereikt|geen |vacant\b|n/?a$|none$|nessun (premio|vincit|assegn)|cancelled|suspended$|sospes[oa]\b|prix non|pas de prix|nie przyznano|neud[eě]l|tba$|tbd$|@$|to be announced|premio non)",re.I)
def bil(t):
    if t.count('(')==t.count(')')+1: t=t+')' if len(t)-t.rfind('(')<60 else t.replace('(','',1)
    elif t.count(')')==t.count('(')+1: t=re.sub(r'\)$','',t) if t.endswith(')') else t.replace(')','',1)
    return t
def pul(t):
    t=re.sub(r'\[[^\]]{0,3}\]','',t); t=SC.sub('',SC.sub('',t)); t=re.sub(r'\s*[∞†‡]+|\*+','',t); t=re.sub(r'^[\s,;:]+|[\s,;:]+$','',re.sub(r'\s+',' ',t))
    return bil(t)
def vir(t):
    m=re.match(r'^["“«„]([^"“”«»]+)["”»“]$',t); t=m[1] if m else t
    if t.count('"')==1: t=t.replace('"','')
    return t.strip()
from libri_fix import correggi,aggiunte
out=[]
for r in A:
    r['a']='l'; r['t']=vir(pul(r['t'])); r['au']=ANNI.sub('',pul(r['au'])); r['ed']=re.sub(r'\s*\(\d+\)$','',pul(r['ed'])); r['c']=r['c'].strip(); r['n']=(r['n'] or '').strip()
    if r['z']: r['t']=ANNI.sub('',r['t'])
    r['au']=re.sub(r'\s*\(?\bex[ -]?(æ|ae)quo\b\)?\s*|\((tie|ed|ED|editor|author|auteur|autore|autor|postum[oae]?|posthum\w*)\)|^(by|di|de l’auteur) ','',r['au'],flags=re.I).strip(' ,;'); r['t']=re.sub(r'\s*\(?\bex[ -]?(æ|ae)quo\b\)?\s*|\s*\(tie\)','',r['t'],flags=re.I)
    if re.fullmatch(r'n/?a|—|–|-|\?',r['ed'].lower()): r['ed']=''
    if r['au'].isupper() and len(r['au'])>6: r['au']=r['au'].title()
    out+=correggi(r) 
out+=aggiunte()
# stessa sigla di un premio per fumetti: qui si aggiunge «libri»
for r in out:
    if r['p'] in ('guardian','latimes','libraires'): r['p']+='libri'
scarti=[r for r in out if not(r['t'] and not NO.search(r['t']) and not NO.search(r['au'] or ''))]; out=[r for r in out if r not in scarti]
print('scartati',len(scarti),sorted({(r['p'],r['t'][:50],r['au'][:20]) for r in scarti}))
uni={};Q=[]
for r in out:
    k=(r['p'],r['y'],r['c'],re.sub(r'\W+','',r['t']).lower())
    if k in uni and not r['z']:
        q=uni[k]; g=q['au'].lower(); nv=[a for a in re.split(r',\s*|\s+(?:and|e|et|y|und)\s+',r['au']) if a.strip() and a.strip().lower() not in g]
        if nv: q['au']=', '.join([x for x in [q['au']]+nv if x])
        q['l']=q['l'] or r['l']; q['ed']=q['ed'] or r['ed']; continue
    uni[k]=r; Q.append(r)
json.dump(Q,open(CART+'r_libri.json','w'),ensure_ascii=False); print(len(A),'->',len(Q),'premi',len({r['p'] for r in Q}))
