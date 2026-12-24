#!/usr/bin/env python3
"""Legge da OpenCritic il voto medio della critica per i videogiochi di database/dati.js e lo scrive in voti_videogiochi.json.

Uso: python3 videogiochi.py, dopo costruisci.py; poi si rilancia costruisci.py, che legge voti_videogiochi.json.

OpenCritic pubblica l'elenco dei giochi (sitemap) e in ogni scheda il voto e il numero di recensioni in forma leggibile dai programmi.
Un gioco si abbina solo se il titolo è lo stesso, a parte maiuscole, accenti e punteggiatura, o se sta in ALTRI_NOMI. Gli altri
restano senza voto: meglio nessun voto che quello di un gioco simile. Il rapporto elenca quelli non trovati e gli anni che non tornano.
Ogni volta si rileggono tutte le schede abbinate, una al secondo.
"""
import json
import re
import time
import unicodedata
import urllib.request
from datetime import date
from pathlib import Path

QUI = Path(__file__).resolve().parent
USCITA = QUI / 'voti_videogiochi.json'
SITO = 'https://opencritic.com'
ALTRI_NOMI = {  # stesso gioco, nome diverso; controllati a mano
    'Alan Wake II': '/game/15022/alan-wake-2',
    'F1 25: 2026 Season Edition': '/game/18323/f1-25',
    'Fall Guys': '/game/9913/fall-guys-ultimate-knockout',
    'Fortnite': '/game/6228/fortnite-battle-royale',
    'Little Nightmares II: Enhanced Edition': '/game/10644/little-nightmares-ii',
    'Metal Gear Solid Master Collection: Volume 1': '/game/15162/metal-gear-solid-master-collection-vol-1',
    'Rocket League: Game of the Year Edition': '/game/1055/rocket-league',
    'eFootball PES 2021 Season Update': '/game/9837/efootball-pes-2021',
}


def scarica(indirizzo):
    richiesta = urllib.request.Request(indirizzo, headers={'User-Agent': 'Mozilla/5.0'})
    for attesa in (5, 20, 0):
        try:
            with urllib.request.urlopen(richiesta, timeout=60) as r:
                return r.read().decode('utf-8')
        except OSError:
            if not attesa:
                raise
            time.sleep(attesa)


def chiave(titolo):
    piatto = unicodedata.normalize('NFD', titolo.lower().replace('&', 'and')).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', piatto)


def elenco():
    giochi = {}
    for mappa in re.findall(r'https://[^<\s]+games[^<\s]+\.xml', scarica(SITO + '/sitemap.xml')):
        for via in re.findall(r'https://opencritic\.com(/game/\d+/[^<\s/]+)', scarica(mappa)):
            giochi.setdefault(chiave(via.split('/')[-1]), set()).add(via)
    return giochi


def scheda(via):
    for blocco in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', scarica(SITO + via), re.S):
        dati = json.loads(blocco)
        if dati.get('@type') == 'VideoGame':
            return dati
    raise ValueError(f'scheda senza dati: {via}')


def main():
    dati = json.loads((QUI.parents[1] / 'database/dati.js').read_text(encoding='utf-8').removeprefix('window.DATA=').strip().removesuffix(';'))
    voci = next(s for s in dati['sezioni'] if s['id'] == 'videogiochi')['voci']
    giochi, voti, assenti = elenco(), {}, []
    if len(giochi) < 5000:
        raise SystemExit(f'elenco di OpenCritic incompleto: {len(giochi)} giochi')
    for v in voci:
        # OpenCritic aggiunge l'anno al nome dei rifacimenti (Until Dawn 2024): se c'è quello dell'anno giusto vale lui
        vie = [ALTRI_NOMI[v['t']]] if v['t'] in ALTRI_NOMI else sorted(giochi.get(chiave(v['t'] + v.get('y', '')), giochi.get(chiave(v['t']), [])))
        if len(vie) != 1:
            assenti.append(v['t'] + (' (più giochi con questo titolo)' if len(vie) > 1 else ''))
            continue
        time.sleep(1)
        trovato = scheda(vie[0])
        media = trovato.get('aggregateRating') or {}
        anno = (trovato.get('datePublished') or '')[:4]
        if anno and v.get('y') and abs(int(anno) - int(v['y'])) > 1:
            print(f'anno diverso: {v["t"]} {v["y"]}, su OpenCritic {trovato["name"]} {anno} {vie[0]}')
        voto = media.get('ratingValue')
        voti[v['t']] = {'u': vie[0], 'il': date.today().isoformat(), **({'c': round(float(voto)), 'nc': int(media['reviewCount'])} if voto and float(voto) > 0 else {})}
    righe = ',\n'.join(f'{json.dumps(t, ensure_ascii=False)}: {json.dumps(voti[t], ensure_ascii=False)}' for t in sorted(voti))
    USCITA.write_text('{\n' + righe + '\n}\n', encoding='utf-8')
    print(f'{len(voci)} giochi, {sum("c" in x for x in voti.values())} con voto, {sum("c" not in x for x in voti.values())} con scheda ma senza voto')
    print('non trovati:', '; '.join(assenti))


if __name__ == '__main__':
    main()
