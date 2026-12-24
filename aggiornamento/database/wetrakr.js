// Legge da wetrakr.com quello che l'esportazione non contiene: regista dei film, ideatore delle serie e, se mancano, generi e paesi
// (wetrakr.json), più i voti di Rotten Tomatoes che la scheda riporta (voti_rt.json).
//
// Uso: node wetrakr.js (serve Playwright), dopo costruisci.py; poi si rilancia costruisci.py, che legge wetrakr.json.
//
// Per ogni titolo incompleto di database/dati.js cerca il codice IMDb sul sito e apre la scheda, come farebbe una persona.
// Chi è già in wetrakr.json non viene più cercato per regista e generi: per riprovare un titolo si toglie la sua riga.
// I voti cambiano: ogni volta si leggono quelli mancanti e i più vecchi di GIORNI, dal meno recente, al massimo RILETTI.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const USCITA = path.join(__dirname, 'wetrakr.json'), VOTI = path.join(__dirname, 'voti_rt.json'), DATI = path.join(__dirname, '../../database/dati.js');
const SITO = 'https://wetrakr.com', INSIEME = 6, GIORNI = 28, RILETTI = 600;

const leggi = f => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : {}, archivio = leggi(USCITA), voti = leggi(VOTI);
const scrivi = (f, o) => fs.writeFileSync(f, '{\n' + Object.keys(o).sort().map(c => JSON.stringify(c) + ': ' + JSON.stringify(o[c])).join(',\n') + '\n}\n');
const salva = () => { scrivi(USCITA, archivio); scrivi(VOTI, voti); };
const oggi = new Date().toISOString().slice(0, 10), limite = new Date(Date.now() - GIORNI * 864e5).toISOString().slice(0, 10);

function daCercare() {
  const dati = JSON.parse(fs.readFileSync(DATI, 'utf8').slice('window.DATA='.length).trim().replace(/;$/, '')), codici = new Map(), vecchi = [];
  for (const s of dati.sezioni.filter(s => s.id === 'film' || s.id === 'serie')) for (const v of s.voci) {
    const m = /(tt\d+)|themoviedb\.org\/((?:movie|tv)\/\d+)/.exec(v.u || ''), c = m && (m[1] || m[2]);
    // delle serie si guardano tutte: Wikidata a volte dà il regista al posto dell'ideatore
    const incompleto = c && !archivio[c] && (s.id === 'serie' || !v.a || !v.g || !v.p);
    if (incompleto || (c && !voti[c])) codici.set(c, { titolo: v.t, incompleto });
    else if (c && voti[c].il < limite) vecchi.push([c, { titolo: v.t }]);
  }
  vecchi.sort((a, b) => voti[a[0]].il.localeCompare(voti[b[0]].il));
  return [...codici, ...vecchi.slice(0, RILETTI)];
}

async function apri(p, indirizzo, richiesta) { // cambia pagina dentro il sito, senza ricaricarlo, e aspetta i dati che la pagina carica
  const attesa = p.waitForResponse(r => new URL(r.url()).pathname + new URL(r.url()).search === richiesta || r.url().startsWith(SITO + richiesta + '&'), { timeout: 20000 });
  attesa.catch(() => {});
  await p.evaluate(x => { history.pushState({}, '', x); dispatchEvent(new PopStateEvent('popstate', { state: {} })); }, indirizzo);
  const r = await attesa;
  if (!r.ok()) throw new Error(indirizzo + ' ' + r.status());
  return r.json();
}

async function scheda(p, codice, titolo) {
  const imdb = codice.startsWith('tt'), q = encodeURIComponent(imdb ? codice : titolo).replace(/'/g, '%27');
  const trovati = (await apri(p, '/search?q=' + q, '/proxy/search?q=' + q)).filter(x => x.type === 'movie' || x.type === 'show');
  for (const x of trovati.slice(0, imdb ? 2 : 5)) {
    const via = (x.type === 'movie' ? '/movies/' : '/shows/') + x.id, d = await apri(p, via, '/proxy/frontend' + via);
    if (imdb ? d.ids?.imdb?.id !== codice : codice !== (x.type === 'movie' ? 'movie/' : 'tv/') + d.ids?.tmdb?.id) continue;
    const rt = d.ratings?.rottentomatoes || {}, id = d.ids?.rottentomatoes?.id;
    // c critica (Tomatometer), nc recensioni, p pubblico (Popcornmeter), u pagina su rottentomatoes.com
    voti[codice] = { c: rt.critics?.rating ?? undefined, nc: rt.critics?.votes ?? undefined, p: rt.audience?.rating ?? undefined, u: id && String(id).replace(/^\/+/, '') || undefined, il: oggi };
    const nomi = lista => [...new Set((lista || []).map(n => n.name))];
    return { t: titolo.startsWith('(id ') ? (d.origin_country || []).includes('IT') && d.original_title || d.title : undefined, a: nomi(x.type === 'movie' ? d.directors : d.creators), r: x.type === 'show' ? nomi(d.directors) : undefined,
      g: d.genres || [], p: (d.production_countries?.length ? d.production_countries : d.origin_country) || [] };
  }
  voti[codice] = { il: oggi };
  return { assente: 1 };
}

(async () => {
  const coda = daCercare(), falliti = [], totale = coda.length;
  const browser = await chromium.launch();
  const nuova = async () => {
    const p = await browser.newPage();
    // si caricano solo ricerca e scheda: commenti, liste e simili qui non servono e peserebbero sul sito
    await p.route('**/*', r => {
      const via = new URL(r.request().url()).pathname;
      const inutile = ['image', 'font', 'media', 'stylesheet'].includes(r.request().resourceType()) || (via.startsWith('/proxy/') && !/^\/proxy\/(search|frontend\/(movies|shows)\/\d+)$/.test(via));
      return inutile ? r.abort() : r.continue();
    });
    await p.goto(SITO + '/discover/movies', { waitUntil: 'load', timeout: 60000 }).catch(() => {});
    await p.waitForTimeout(3000);
    return p;
  };
  await Promise.all(Array.from({ length: INSIEME }, async () => {
    let p = await nuova(), letti = 0;
    // la pagina non libera la memoria dei titoli già visti: ogni tanto se ne apre una nuova, e così dopo un errore
    const cambia = async () => { await p.close().catch(() => {}); p = await nuova(); };
    for (let x; (x = coda.shift());) {
      if (++letti % 40 === 0) await cambia();
      for (let prova = 1; prova <= 3; prova++) {
        try { const s = await scheda(p, x[0], x[1].titolo); if (x[1].incompleto) archivio[x[0]] = s; break; } catch (e) {
          if (prova === 3) falliti.push(x[0] + ' ' + e.message.split('\n')[0]); else { await new Promise(f => setTimeout(f, 4000 * prova)); await cambia(); }
        }
      }
      if (coda.length % 20 === 0) { salva(); console.log(totale - coda.length, 'su', totale); }
    }
  }));
  await browser.close(); salva();
  console.log('assenti', Object.values(archivio).filter(x => x.assente).length, 'falliti', falliti);
})();
