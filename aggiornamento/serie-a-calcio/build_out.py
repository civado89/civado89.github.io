"""final.json -> <out>/index.html + <out>/carriere/NN.js"""
import sys, os, json, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from comune import dl, J, oggi
import make_page
NCH = 32
def chunk(pid):
    h = 0
    for ch in str(pid): h = (h * 31 + ord(ch)) % NCH
    return h
out = sys.argv[1]; tpl = sys.argv[2] if len(sys.argv) > 2 else '/tmp/ch.html'
F = json.load(open(dl('sa') + '/final.json'))
GAPS = F.get('GAPS') or "Dal 2001-02 al 2007-08 nessuna fonte dà le posizioni in campo di tutte le gare: per una parte delle squadre i moduli sono dichiarati o ricostruiti, per le altre si contano i reparti dei giocatori, quindi gli esterni a tutta fascia valgono come difensori. Dal 1995-96 al 2000-01 (Transfermarkt) i cartellini non hanno il minuto e le zone europee non sono indicate; le classifiche sono calcolate dai risultati."
lo = make_page.build(tpl, F['D'], F['CLUB'], oggi(), GAPS, NCH, out + '/index.html')
os.makedirs(out + '/carriere', exist_ok=True)
B = [{} for _ in range(NCH)]
for k, v in F['CAR'].items(): B[chunk(k)][k] = v
for k in range(NCH): open(f'{out}/carriere/{k:02d}.js', 'w', encoding='utf-8').write('Object.assign(window.CAR,' + J(B[k]) + ');\n')
print('residui Champions/UEFA:', len(lo), os.path.getsize(out + '/index.html') // 1024, 'KB')
