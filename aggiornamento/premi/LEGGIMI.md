# Aggiornamento del canale dei premi

Il workflow `.github/workflows/premi.yml` gira **il martedì alle 3:30** (ora italiana d'inverno, 4:30 d'estate) e si può lanciare
a mano da *Actions → Aggiorna premi → Run workflow*. Riscarica le fonti dei 390 premi, aggiunge i nuovi vincitori a `premi/dati.js`,
aggiorna i numeri nella scheda della home e scrive in `rapporto.md` che cosa è entrato e che cosa va guardato.

## Che cosa cambia da solo e che cosa no

- L'archivio è `premi/dati.js`: gli anni già chiusi non si riscrivono, così le correzioni fatte a mano restano.
- Entrano i vincitori dell'anno in corso e di quello prima, più gli anni che mancavano del tutto.
- Un premio si aggiorna solo se nella fonte si ritrova almeno il 90% dei vincitori già in archivio. Sotto quella soglia la pagina ha cambiato
  forma o non risponde: il premio resta com'è e finisce nel rapporto.
- Restano fuori, e finiscono nel rapporto: testi provvisori («da assegnare»), anni improbabili, categorie con troppi nomi (di solito sono i candidati)
  e un secondo vincitore dove ce n'è sempre stato uno.
- Se non è confrontabile più di un quarto dei premi il giro si ferma e non pubblica nulla.
- L'importanza non cambia da sola, tranne la durata, che cresce con gli anni.

## File

| File | Che cosa fa |
|---|---|
| `aggiorna.py` | confronto con l'archivio, controlli, pubblicazione, rapporto |
| `estrattori/scarica.py` | download con pausa tra le richieste e indirizzi dei siti ufficiali |
| `estrattori/passi.py` | esegue gli estrattori un'istruzione alla volta: se una pagina cambia si perde solo quel premio |
| `estrattori/bg*.py`, `vg*.py`, `fu*.py`, `li*.py` | lettura delle fonti: giochi da tavolo, videogiochi, fumetti, libri |
| `estrattori/fix.py`, `libri.py`, `libri_fix.py` | pulizia e correzioni a mano |
| `estrattori/meta*.txt` | scheda di ogni premio e punti di importanza |
| `estrattori/finale.py` | punteggi, tipi di categoria, stessa opera in lingue diverse, scrittura di `dati.js` |
| `wikidata.json` | voci di Wikidata già lette, per riconoscere le opere tradotte |

In locale: `pip install -r aggiornamento/requirements.txt`, serve anche `pdftotext`, poi `python aggiornamento/premi/aggiorna.py`.
I download vanno in `~/dl/premi` o nella cartella indicata da `PREMI_LAVORO`: per rileggere le fonti di oggi la cartella dev'essere vuota.

## Da fare a mano

- Guardare `rapporto.md`: i casi sospesi si sistemano correggendo l'estrattore o, per un solo vincitore, aggiungendo la riga in `fix.py` (giochi e fumetti)
  o in `AGG` di `libri_fix.py` (libri) e rilanciando.
- Diamant d'Or, boardgameoftheyear.org, Board Game Designer of the Year e premio alla carriera di Lucca Games non hanno una pagina leggibile in automatico:
  i vincitori sono scritti negli estrattori (`bg2.py`, `fix.py`) e vanno aggiunti lì una volta l'anno.
- Dice Tower Awards e Origins Awards cambiano indirizzo o formato a ogni edizione: se la nuova non compare, controllare `bg2.py`.
- Un premio nuovo ha bisogno di una riga in `meta*.txt` e di un estrattore: al giro dopo entra tutto il suo albo.
