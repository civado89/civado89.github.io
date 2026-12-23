// Legge da wetrakr.com quello che l'esportazione non contiene: regista dei film, ideatore delle serie e, se mancano, generi e paesi.
//
// Uso: node wetrakr.js (serve Playwright), dopo costruisci.py; poi si rilancia costruisci.py, che legge wetrakr.json.
//
// Per ogni titolo incompleto di database/dati.js cerca il codice IMDb sul sito e apre la scheda, come farebbe una persona.
// Chi è già in wetrakr.json non viene riaperto: per riprovare un titolo si toglie la sua riga.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const USCITA = path.join(__dirname, 'wetrakr.json'), DATI = path.join(__dirname, '../../database/dati.js');
const SITO = 'https://wetrakr.com', INSIEME = 4;

const archivio = fs.existsSync(USCITA) ? JSON.parse(fs.readFileSync(USCITA, 'utf8')) : {};
const salva = () => fs.writeFileSync(USCITA, '{\n' + Object.keys(archivio).sort().map(c => JSON.stringify(c) + ': ' + JSON.stringify(archivio[c])).join(',\n') + '\n}\n');

function daCercare() {
  const dati = JSON.parse(fs.readFileSync(DATI, 'utf8').slice('window.DATA='.length).trim().replace(/;$/, '')), codici = new Map();
  for (const s of dati.sezioni.filter(s => s.id === 'film' || s.id === 'serie')) for (const v of s.voci) {
    const m = /(tt\d+)|themoviedb\.org\/((?:movie|tv)\/\d+)/.exec(v.u || ''), c = m && (m[1] || m[2]);
    // delle serie si guardano tutte: Wikidata a volte dà il regista al posto dell'ideatore
    if (c && !archivio[c] && (s.id === 'serie' || !v.a || !v.g || !v.p)) codici.set(c, v.t);
  }
  return [...codici];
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
    const nomi = lista => [...new Set((lista || []).map(n => n.name))];
    return { t: titolo.startsWith('(id ') ? (d.origin_country || []).includes('IT') && d.original_title || d.title : undefined, a: nomi(x.type === 'movie' ? d.directors : d.creators), r: x.type === 'show' ? nomi(d.directors) : undefined,
      g: d.genres || [], p: (d.production_countries?.length ? d.production_countries : d.origin_country) || [] };
  }
  return { assente: 1 };
}

(async () => {
  const coda = daCercare(), falliti = [], totale = coda.length;
  const browser = await chromium.launch();
  await Promise.all(Array.from({ length: INSIEME }, async () => {
    const p = await browser.newPage();
    await p.route('**/*', r => ['image', 'font', 'media', 'stylesheet'].includes(r.request().resourceType()) ? r.abort() : r.continue());
    const entra = () => p.goto(SITO + '/discover/movies', { waitUntil: 'load', timeout: 60000 }).then(() => p.waitForTimeout(3000));
    await entra();
    for (let x; (x = coda.shift());) {
      for (let prova = 1; prova <= 3; prova++) {
        try { archivio[x[0]] = await scheda(p, ...x); break; } catch (e) {
          if (prova === 3) falliti.push(x[0] + ' ' + e.message.split('\n')[0]); else { await p.waitForTimeout(4000 * prova); await entra().catch(() => {}); }
        }
      }
      if (coda.length % 20 === 0) { salva(); console.log(totale - coda.length, 'su', totale); }
    }
  }));
  await browser.close(); salva();
  console.log('assenti', Object.values(archivio).filter(x => x.assente).length, 'falliti', falliti);
})();
