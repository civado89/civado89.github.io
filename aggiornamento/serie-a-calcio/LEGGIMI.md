# Serie A calcio

`aggiorna.py` è quello che gira ogni lunedì: riscarica da ESPN la stagione in corso, la ricalcola e la sostituisce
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

Casi speciali di classifica (spareggi, Calciopoli) in `sa_agg.py`: `SALVE`, `ZMAN` e le note del 2004-05 e 2005-06.
