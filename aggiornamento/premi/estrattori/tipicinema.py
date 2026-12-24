# cinema: tipo di premio a partire dal nome italiano della categoria
import re
RX=lambda s: re.compile(s,re.I)
T=[('Razzie, i peggiori',RX(r'^pegg')),
 ('Altri riconoscimenti',RX(r'^premio (del pubblico( giovane)?|degli studenti( universitari)?)$|^david (giovani|dello spett)')), # chi ha votato è un filtro a parte
 ('Carriera e onorari',RX(r'carriera|onorari|onore|phalke|bresson|fellowship|donostia|visionary|contributo|europeo al cinema|humanitarian|umanitar|thalberg|icona|glory|generazione|maestr|career|life|hersholt|premio speciale$|visconti|clair|cristaldi')),
 ('Cortometraggi',RX(r'cortometragg|mediometragg')),
 ('Documentario',RX(r'documentar')),
 ('Animazione',RX(r'animazion|animat|doppiagg|storyboard|voce')),
 ('Opera prima, esordi e rivelazioni',RX(r'esord|opera prima|rivelazion|emergent|promettent|promessa|giovane|nuovo|nuova|debutt|scopert|cassavetes|futuro|mastroianni')),
 ('Regia',RX(r'regi[ae]\b|regist')),
 ('Attrici e attori',RX(r'attor|attric|interpret|cast\b|coppa volpi|recitaz|bacio|cattivo|eroe|urlo|combattiment|coppia|squadra|spavent|comic[ao]\b|personagg|bambino|controfig|stunt|duo|alchimia|momento|battut|scena')),
 ('Sceneggiatura e soggetto',RX(r'sceneggiat|soggett|dialogh|adattament|scrittur|copion|storia\b')),
 ('Per genere, lingua e tema',RX(r'^miglior film (commedia|a distribuzione)')),
 ('Musica e sonoro',RX(r'music|colonna|canzon|sonor|suono|missagg|testi|playback|coreograf|composit|cantant')),
 ('Fotografia, montaggio ed effetti',RX(r'fotograf|montagg|effett|tecnic|artistic[oa]$|artist')),
 ('Scene, costumi e trucco',RX(r'scenograf|costum|trucc|acconciat|arredament|parrucc')),
 ('Film straniero e internazionale',RX(r'stranier|internazional|europe|iberoameric|asiatic|non americ|non in lingua|americano|lingua inglese|giappon|continent|mondo')),
 ('Per genere, lingua e tema',RX(r'commedia|horror|fantas|azione|thriller|supereroi|western|musical|ragazzi|famigli|dramm|popolar| in [a-z]+$|poliz|avventur|storic|indipendent|sociale|ambient|integrazione|nazional')),
 ('Produzione',RX(r'produtt|produzion|casa di|coproduz|distribu|manifest|locandin|casting|poster')),
 ('Altri riconoscimenti',RX(r'.'))]
NONFILM=RX(r'attric|attor|carriera|fotograf|montagg|sonor|missagg|sceneggi|compositor|rivelazion|adattament|effetti|bresson|peggior|razzie')
PERSONE={'Attrici e attori','Carriera e onorari','Regia','Opera prima, esordi e rivelazioni','Sceneggiatura e soggetto','Musica e sonoro','Fotografia, montaggio ed effetti','Scene, costumi e trucco','Razzie, i peggiori','Produzione'}
def tipocinema(r):
    if r['m'] and not NONFILM.search(r['c']): return 'Miglior film'
    for n,x in T:
        if x.search(r['c']): return n
