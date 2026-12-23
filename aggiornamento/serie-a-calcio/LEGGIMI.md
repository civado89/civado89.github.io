# Serie A calcio

`aggiorna.py` è quello che gira ogni martedì: riscarica da ESPN la stagione in corso, la ricalcola e la sostituisce
in `serie-a-calcio-archivio/index.html` (più i blocchi `carriere/NN.js` dei giocatori della stagione).

Costruzione completa dell'archivio (una volta sola, cache in `~/dl/sa`):

1. `fetch.py ita.1 2001 … 2026` e `athletes.py`: gare, distinte, classifiche e schede giocatore ESPN (2001-02 → oggi).
2. 1995-96 → 2000-01: partite Transfermarkt raccolte dal browser (file JSON), poi `tm_players.py file.json` (Wikidata) e `tm_conv.py file.json`.
3. `wdmatch.py` (giocatori ESPN su Wikidata), `car_run.py` (carriere da Wikipedia), `prep_roles.py` (lato e reparto da Wikipedia).
4. `sa_agg.py` (moduli, titolari, minuti, classifiche), `finish.py` (allenatori, nazionalità, movimenti), `build_out.py <cartella>`
   (pagina con l'interfaccia della Champions, tramite `make_page.py`, e carriere a blocchi).

Nomi: ESPN a volte riassegna l'id di un vecchio giocatore a un altro (es. Cristian Molinaro diventato «Christian Molina», nato nel 1998)
o usa un id segnaposto per i giocatori non identificati. `checknames.py` (dopo `finish.py`, con `nomi_corretti.json` tolto) li trova dall'età
impossibile e dalle rose delle voci it.wikipedia «<Club> AAAA-AAAA» e scrive le correzioni, poi copiate in `nomi_corretti.json`.

Una voce di `nomi_corretti.json` con il campo `id` sposta le presenze sull'id giusto (stesso giocatore con due id, o due giocatori con lo stesso id).

Distinte: tra il 2001-02 e il 2011-12 molte distinte ESPN sono vuote (Sampdoria 2004-05, Bologna 2003-04, Atalanta 2002-03…), senza nomi
o con più o meno di undici titolari. `distinte_integrate.json` dice per ognuna chi ha giocato, con i minuti dei cambi, da calcio-seriea.net
(fino al 2004-05) e Foot Mercato (dal 2005-06); `integra()` in `sa_agg.py` lo applica alla gara ESPN, che resta la fonte di reparti,
posizioni, gol e cartellini per chi era già in distinta. Le presenze ottenute sono state confrontate con quelle delle carriere di Wikipedia.

Global Sports Archive: dal 2001-02 al 2006-07 (e in 12 distinte del 2007-09) `gare_2001_2009.json.gz` sostituisce la distinta ESPN: `gare` ha titolari,
panchina, numeri, cambi, gol e cartellini di ogni squadra-gara; `da_gsa()` in `sa_agg.py` li applica alla gara ESPN dopo `integra()` e `correggi()`.
Per ogni gara è stata scelta la fonte che avvicina di più le presenze a quelle di Wikipedia (uguali per il 93-99% dei giocatori, prima 83-89% nel 2001-06).
Tre gare tengono i gol di ESPN perché quelli di GSA non tornano con il risultato: Verona-Perugia 2001-02, Como-Udinese 2002-03, Messina-Empoli 2005-06.

Moduli 2001-2009: `campo` nello stesso file ha modulo e dieci giocatori dalla difesa all'attacco, da destra a sinistra, con 1 = dichiarato e 0 = ricostruito.
Il 2008-09 viene dallo European Soccer Database (Kaggle, licenza ODbL). Dal 2001-02 al 2007-08 i moduli dichiarati sono dei tabellini di asromaultras.org,
asrtalenti.altervista.org, manicomioblucerchiato.it, magliarossonera.it e altri siti storici; gli altri sono stimati dall'ordine dei nomi e dalle posizioni
abituali. Su gare note tenute fuori dal calcolo la stima accettata è giusta nell'83-93% dei casi. Una squadra entra solo se almeno metà delle gare è coperta;
nella pagina `mf` = [gare dichiarate, gare ricostruite]. Gli script della stima sono fuori dal repo perché le stagioni sono chiuse.

Stessa persona con due id: `stessa_persona.json` {id: id da tenere} unisce i giocatori a cui ESPN o Transfermarkt danno id diversi in stagioni diverse
(Miccoli, Cozza, Muzzi, Bucci…), verificati con nome, nascita e carriera. `nomi_grafia.json` {id: nome} corregge i nomi scritti male.

Reparti: `ruoli_manuali.json` corregge ESPN. La chiave è l'id del giocatore (vale sempre) oppure `AAAA-AA|Squadra|id` (vale per quella stagione);
il valore è `GOALKEEPER`, `DEFENDER`, `MIDFIELDER` o `FORWARD` seguito dal nome. Nelle stagioni 2001-02 → 2008-09, senza posizioni in campo,
il reparto di ogni gara è quello indicato da ESPN per quella gara e non uno solo per tutta la carriera.

Casi speciali di classifica (spareggi, Calciopoli) in `sa_agg.py`: `SALVE`, `ZMAN` e le note del 2004-05 e 2005-06.
