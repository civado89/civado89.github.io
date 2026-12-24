import re
S=lambda s:set(s.split())
DEF={'Fantascienza e fantasy':S('urania hugolibri nebula locus wfa clarke bsfa pkd campbell dragonlibri mythopoeic prometheus otherwise rosny imaginairelibri kurdlasswitz zajdel'),
'Giallo e noir':S('scerbanenco tedeschi edgar dagger steel anthony agatha theakston macavity barry glasskey policiere orfevres hammett krimi'),
'Horror':S('stokerlibri'),'Ragazzi':S('lodestar stregaragazzi bancarellino andersen newbery caldecott printz carnegie greenaway guardianlibri smarties hca alma griffel'),
'Saggistica':S('stregasaggistica estense acqui pozzale asimov galileo baillie royalsociety wolfson orwell bancsport rigoni friedenspreis'),
'Poesia':S('stregapoesia eliot griffin forward'),'Esordi':S('calvino berto fante penhemingway desmond centerfiction'),'Racconti':S('chiara caine penmalamud'),'Rosa':S('rita')}
PD={p:k for k,v in DEF.items() for p in v}
RX=lambda s: re.compile(s,re.I)
REG=[('Poesia',RX(r'poes|poetr|\bpoem|poetica|best (first )?collection|haiku|lyrik|poeta')),
('Traduzione',RX(r'traduz|traduttor|translat|übersetz|tradott(?!a)')),
('Fumetti e graphic novel',RX(r'\bgraphic|manga|comic|fumett')),
('Teatro',RX(r'teatro|drama\b|\bplay')),
('Ragazzi',RX(r'ragazz|child|young|kids|teen|\byears\b|bambin|barn og|picture book|middle grade|junior|0/6|6/9|9/12|albo illustr|\banni\b|juvenile|gialli per|goodreads young')),
('Cucina, sport e tempo libero',RX(r'cook|food|sport|lifestyle|travel|umorismo|humor')),
('Esordi',RX(r'first (?!half)|debut|esord|opera prima|newcomer|emerging|nuov[ao] auto|under 35|seidenbaum|best first')),
('Racconti',RX(r'short|raccont|novelette|novella|nouvelle|single')),
('Rosa',RX(r'romance|romantic|romantasy|regency|chick')),
('Horror',RX(r'horror')),
('Giallo e noir',RX(r'myster|thriller|crime|giall|noir|suspense|detective')),
('Fantascienza e fantasy',RX(r'fantasy|science fiction|sci-fi|fantasc|paranormal')),
('Saggistica',RX(r'sagg|non-?fiction|biograf|biograph|memoir|memorie|histor(?!ical (fict|nov|rom|myst))|storia|storico|science(?! fic)|scienc|critic|document|current|affairs|philos|religion|arts|sakprosa|faglit|technolog|giornalis|studi|business|self-help|ideas|politic|divulg|montagna|true crime|reference|essay|letters|saggio|\bessai|econom|poli?tic')),
('Narrativa',RX(r'narrat|romanz|fiction|novel|roman\b|literature|letteratura|prosa'))]
MIX=S('nyt10 pozzale waterstones nspublieks stella ondaatje bokhandler aretsbok magnesia nba_')
TC=RX(r'true crime|critical|non-?fiction|biograph')
def tipolibro(r):
    p,c=r['p'],r['c']
    if r['z']: return 'Autori e carriera'
    if p in('anthony','agatha','macavity','barry','edgar') : 
        for k in ('Ragazzi','Racconti','Esordi'):
            if dict(REG)[k].search(c) and not TC.search(c): return k
        return 'Saggistica' if TC.search(c) else 'Giallo e noir'
    if p=='rita': return 'Esordi' if re.search('First',c) else 'Rosa'
    if p in('hugolibri','nebula','imaginairelibri','rosny','zajdel','locus','mythopoeic','dragonlibri'):
        for k in ('Ragazzi','Racconti','Horror'):
            if dict(REG)[k].search(c): return k
        return 'Saggistica' if 'aggio' in c else 'Traduzione' if 'Traduz' in c else 'Esordi' if 'prima' in c else 'Fantascienza e fantasy'
    if p in('andersen',): return 'Ragazzi'
    if p=='acqui': return 'Narrativa' if 'Romanzo' in c else 'Saggistica'
    if p in('chiara','caine'): return 'Racconti'
    if p=='orwell': return 'Narrativa' if re.search(r'(?<!on-)(?<!on)fiction',c,re.I) else 'Saggistica'
    if p in MIX and not re.search('esord|poes',c,re.I): return 'Narrativa e saggistica insieme'
    if c=='Romanzo o poesia' or p=='scott': return 'Narrativa'
    if re.search('true crime',c,re.I): return 'Saggistica'
    for k,x in REG:
        if x.search(c): return PD.get(p,k) if k=='Narrativa' else k
    return PD.get(p,'Narrativa')
if __name__=='__main__':
    import json
    from collections import Counter,defaultdict
    R=json.load(open(CART+'r_libri.json')); C=defaultdict(Counter)
    for r in R: C[tipolibro(r)][r['p']+': '+r['c'][:46]]+=1
    for k,v in sorted(C.items(),key=lambda x:-sum(x[1].values())): print('##',k,sum(v.values()),len(v),' ; '.join(f'{a} {n}' for a,n in v.most_common(70)))
