# Aggiornamento automatico degli archivi

Il workflow `.github/workflows/aggiorna.yml` gira **il martedì alle 5:30** (ora italiana d'inverno, 6:30 d'estate)
e si può lanciare a mano da *Actions → Aggiorna archivi → Run workflow*, scegliendo anche solo alcuni archivi.

Per ogni archivio riscarica **solo la stagione in corso** (quelle segnate come `live` nella pagina più quella che,
in base alla data, dovrebbe essere iniziata), la ricalcola con gli stessi script usati per costruire l'archivio
e la sostituisce dentro `index.html`. Le stagioni chiuse non vengono mai toccate: i loro dati sono già nella pagina.
Una stagione smette di essere `live` da sola quando c'è il campione (finale EuroLeague, finale scudetto,
Finals NBA, finale di Champions; per la Serie A calcio quando la stagione finisce in base alla data). Poi il workflow fa il commit e GitHub Pages ripubblica il sito.

| Archivio | Cartella | Fonte | Durata indicativa |
|---|---|---|---|
| EuroLeague | `euroleague/` | feed ufficiale `feeds.incrowdsports.com` | 1 minuto |
| Serie A (campionato e Coppa Italia) | `serie-a/` | API `legabasket.it` (2 s tra richieste) | 6 minuti |
| NBA | `nba/` | `basketball-reference.com` (~4 s tra pagine) | 5 minuti |
| Champions League | `champions/` | API UEFA, Wikidata, Wikipedia | 15-20 minuti |
| Serie A calcio | `serie-a-calcio/` | API ESPN `site.api.espn.com`, Wikidata, Wikipedia | 10-15 minuti |
| Cibo e Luoghi, Tifoserie di sinistra | `muse/` | copie pubbliche Muse (browser Playwright) | 1 minuto |

Il canale dei premi ha un workflow suo, il martedì: vedi `premi/LEGGIMI.md`.

`comune.py` legge e riscrive i dati incorporati nelle pagine (`let DATA=`, `const CLUB=`, ...): l'interfaccia
resta quella pubblicata, cambia solo il contenuto. In locale: `pip install -r aggiornamento/requirements.txt`
e poi `python aggiornamento/aggiorna.py nba` (i download vanno in `~/dl`, o nella cartella indicata da `DL`).

**Muse** è un caso a parte: non ci sono stagioni, `muse/aggiorna.py` riscarica per intero le copie pubbliche di
Cibo e Luoghi e Tifoserie di sinistra (`index.html` + `assets/data.js`) e le mette in `cibo-e-luoghi/` e
`tifoserie-di-sinistra/`. Il sito mostra quindi i dati dell'ultima volta che le copie sono state ripubblicate su Muse.
Se Muse cambia indirizzo dei link, vanno aggiornati in `PROGETTI` dentro lo script.

**Database di Stefano** (`database/`) non passa da questo workflow: i dati partono dal suo computer. Si rigenera nel giro
settimanale del martedì sera con `database/costruisci.py`, e `database/controlla.py` confronta il risultato con la versione
sul sito prima di pubblicarla. Dal database privato escono solo le sezioni e i campi elencati in `costruisci.py`.
I voti sono pubblici, non suoi: Rotten Tomatoes (`wetrakr.js`, poi `rottentomatoes.py`), Goodreads, BoardGameGeek, OpenCritic (`videogiochi.py`).

## Ruoli dei giocatori

**Basket.** `ruoli/ruoli_basket.json` contiene il ruolo dichiarato dei giocatori di EuroLeague e Serie A (1 = playmaker,
5 = centro, anche valori intermedi per i ruoli doppi), raccolto da Wikipedia, Wikidata, Basketball-Reference e Lega Basket.
`ruoli/basket.py` parte da lì e sposta il giocatore di poco (al massimo 0,35) secondo le statistiche della stagione. Chi non è in tabella viene
cercato durante l'aggiornamento; se nessuna fonte dà un ruolo preciso resta la stima da altezza e statistiche, che da sola sbaglia
facilmente (era l'origine di Childress ala grande e Printezis centro). L'NBA usa le stime di posizione di Basketball-Reference.
In `slots.py` le riserve vanno nella colonna del loro ruolo, anche se le colonne risultano di lunghezza diversa. A ruoli quasi pari conta
l'altezza (`ordina` per i titolari, `fuori_altezza` per le riserve): il più alto va nel ruolo più vicino a canestro; tra playmaker e guardia
conta invece chi fa più assist. Se manca il ruolo preciso, l'altezza pesa già nella stima iniziale.

**Calcio.** Dove la fonte dà le posizioni in campo contano quelle. Dove non le dà (Serie A 2001-02 → 2008-09, Champions
1995-96 → 2000-01) conta il reparto: in Serie A quello indicato da ESPN gara per gara, in Champions quello UEFA, corretti con
`serie-a-calcio/ruoli_manuali.json` e `champions/pos_manual.json` quando Wikipedia e Wikidata li smentiscono. In porta va solo un portiere.
Le distinte che mancano o sono sbagliate alla fonte sono in `serie-a-calcio/distinte_integrate.json` e `champions/distinte_integrate.json`.

## Errori delle fonti già corretti

- **Lega Basket**: chi è tesserato due volte per la stessa squadra compare con la riga ripetuta o con gare e punti raddoppiati
  (`senza_doppi` e `RADDOPPIATI` in `serie-a/lagg.py`). Controllo: gare e punti contro Basketball-Reference, dal 2000-01 in poi.
- **ESPN, Serie A calcio**: rigori mancanti, gol ripetuti, un risultato sbagliato e una gara mai segnata come giocata sono in
  `serie-a-calcio/gare_corrette.json` (fonte: calcio-seriea.net).
- **ESPN, distinte Serie A calcio 2001-2007**: sostituite con Global Sports Archive (`serie-a-calcio/gare_2001_2009.json.gz`), che contiene anche
  i moduli 2001-2009 da European Soccer Database e siti storici dei club. Dettagli in `serie-a-calcio/LEGGIMI.md`.
- **Due id per la stessa persona**: `serie-a-calcio/stessa_persona.json` (182 casi); nomi scritti male in `nomi_grafia.json`.
- **Transfermarkt, 1995-2001**: scrive «Autorete» e nel 1996-97 ha panchine incomplete; `tm_conv.py` ne tiene conto.
- **Carriere da it.wikipedia**: i nomi dei club passano da `club_da_template` (salta `{{Bandiera}}` e simili); le mezze stagioni
  («gen.-giu. 2004») prendono la stagione dal link. Da questi nomi dipendono i movimenti di mercato in corso di stagione.
- **Altezze EuroLeague** assenti nel feed ufficiale: da Wikipedia, Wikidata, Lega Basket e Basketball-Reference.

Da sistemare a mano ogni tanto:
- **NBA Cup**: il vincitore di ogni stagione va aggiunto in `nba/cup.json`.
- **Correzioni di ruolo**: `euroleague/overrides.json`, `serie-a/overrides.json`, `champions/pos_manual.json`, `serie-a-calcio/ruoli_manuali.json`.
- **Serie A calcio, casi speciali di classifica** (squadre salve allo spareggio, scudetti revocati): `SALVE` e note in `serie-a-calcio/sa_agg.py`.
- Se basketball-reference blocca gli indirizzi di GitHub (errore 403 o 429 nel log), l'NBA fallisce da sola
  e gli altri archivi si aggiornano lo stesso.
