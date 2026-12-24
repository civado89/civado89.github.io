'use strict';
const $ = s => document.querySelector(s);
// aggiunge nodi e testi con appendChild: in Safari un'estensione può intercettare append() e romperlo quando riceve testo
const metti = (p, ...x) => { for (const y of x) p.appendChild(y instanceof Node ? y : document.createTextNode(y)); };
const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
const num = n => n.toLocaleString('it', { useGrouping: 'always' });
const semplice = x => x.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const btn = (cls, txt, fn) => { const b = el('button', cls, txt); b.type = 'button'; b.addEventListener('click', fn); return b; };
// un errore non deve lasciare la pagina vuota e muta: si vede, e il resto va avanti
function guasto(dove, e) {
  const g = $('#guasto'); g.hidden = false;
  g.textContent = 'Qualcosa non ha funzionato (' + dove + '): ' + (e && e.message || e) + (e && e.line ? ', riga ' + e.line : '') + '. ' + navigator.userAgent;
  console.error(dove, e);
}
const prova = (dove, fn) => { try { return fn(); } catch (e) { guasto(dove, e); return null; } };
addEventListener('error', e => { if (e.message) guasto('pagina', e.error || e.message); });
const CORTI = 12, PASSO = 40, PAGINA = 120;

const AMBITI = ['Giochi da tavolo e di ruolo', 'Videogiochi', 'Fumetti', 'Libri'];
const LIVELLI = ['Massima', 'Alta', 'Media', 'Minore'];
const CHI = { 3: 'Professionisti del settore', 2: 'Giuria o critica', 1: 'Lettori, giocatori e pubblico', 0: 'Redazione di una testata' };
const COLORE = i => 'var(--l' + i + ')';

// ---- dati: premi, vincitori, opere
const premi = DATI.P.map((p, i) => ({ ...p, i, t: p.n, imp: LIVELLI[p.lv], pae: p.pa, chiv: CHI[p.cd], amb: new Set(), stato: p.f ? 'Fermi o senza edizioni recenti' : 'Ancora assegnati' }));
const slug = x => semplice(x).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const opere = DATI.T.map(t => ({ t, r: [] }));
const vincitori = DATI.R.map(([c, y, t, au, ed, n, o, z, l]) => {
  const [pi, cat, a, ti, m] = DATI.C[c], p = premi[pi];
  p.amb.add(AMBITI[a]);
  const v = { y, t, au, ed, n, z, l, cat, m, p, amb: AMBITI[a], a, imp: p.imp, pre: p.n, pae: p.pae, chiv: p.chiv, tipo: DATI.TIPI[ti], chi: z ? 'Persone, studi ed editori' : 'Opere', dec: 'Anni ' + (y - y % 10), o: null };
  if (o >= 0) { v.o = opere[o]; opere[o].r.push(v); opere[o].amb = v.amb; opere[o].a = v.a; }
  return v;
});
for (const p of premi) p.amb = [...p.amb];
const usati = new Map();
for (const o of opere) { const s = 'gvfl'[o.a] + '-' + slug(o.t), n = usati.get(s) || 0; usati.set(s, n + 1); o.id = n ? s + '-' + (n + 1) : s; }
const operaDa = new Map(opere.map(o => [o.id, o])), premioDa = new Map(premi.map(p => [p.id, p]));

// ---- filtri: valgono per tutte le viste, così passando da una all'altra restano
const F = {
  amb: { nome: 'Ambito', ordine: [AMBITI[1], AMBITI[0], AMBITI[2], AMBITI[3]] },
  imp: { nome: 'Importanza', ordine: LIVELLI, oro: true },
  dec: { nome: 'Decennio', anni: true },
  y: { nome: 'Anno', anni: true },
  pre: { nome: 'Premio', cerca: true, premi: true },
  tipo: { nome: 'Tipo di categoria', cerca: true },
  pae: { nome: 'Paese del premio' },
  chiv: { nome: 'Chi decide', ordine: Object.keys(CHI).reverse().map(k => CHI[k]) },
  chi: { nome: 'Chi ha vinto', ordine: ['Opere', 'Persone, studi ed editori'] },
  stato: { nome: 'Stato', ordine: ['Ancora assegnati', 'Fermi o senza edizioni recenti'] }
};
const perAnno = (a, b) => b.y - a.y || a.p.lv - b.p.lv || a.p.i - b.p.i || b.m - a.m;
const VISTE = {
  vincitori: {
    nome: 'Vincitori', voci: vincitori, filtri: ['amb', 'imp', 'dec', 'y', 'pre', 'tipo', 'pae', 'chiv', 'chi'], principale: true, cerca: 'Cerca titolo, autore, editore, premio o categoria',
    nota: 'Per ogni anno prima i premi più importanti. All’inizio vedi solo la categoria principale di ogni premio (il gioco dell’anno, il miglior romanzo, la miglior opera); con «Tutte le categorie» compaiono anche le altre.',
    ordini: { y: ['Più recenti', perAnno], v: ['Più antichi', (a, b) => a.y - b.y || perAnno(a, b)], i: ['Importanza del premio', (a, b) => a.p.i - b.p.i || b.y - a.y || b.m - a.m], t: ['Titolo A-Z', (a, b) => a.t.localeCompare(b.t, 'it')] }
  },
  opere: {
    nome: 'Opere più premiate', voci: vincitori, filtri: ['amb', 'imp', 'dec', 'y', 'tipo', 'pre', 'pae', 'chiv'], principale: false, cerca: 'Cerca un’opera',
    nota: 'La classifica conta i premi che passano i filtri. Il peso somma il punteggio di importanza di ogni premio vinto, una volta sola per premio: uno Spiel des Jahres (14 punti) vale più di quattro premi da 3. Tra i videogiochi contano anche i giochi dell’anno di molte riviste e un romanzo può vincere solo i premi del suo paese o della sua lingua, quindi la classifica ha senso dentro un ambito, non tra ambiti diversi.',
    ordini: { p: ['Peso dei premi', (a, b) => b.peso - a.peso || b.pr - a.pr], d: ['Premi diversi', (a, b) => b.pr - a.pr || b.peso - a.peso], n: ['Vittorie totali', (a, b) => b.n - a.n || b.peso - a.peso] }
  },
  premi: {
    nome: 'I premi', voci: premi, filtri: ['amb', 'imp', 'pae', 'chiv', 'stato'], cerca: 'Cerca un premio',
    nota: 'Apri una scheda per vedere storia, chi decide, come si arriva al punteggio e l’albo dei vincitori.',
    ordini: { i: ['Importanza', (a, b) => a.i - b.i], d: ['Più antichi', (a, b) => a.d - b.d], k: ['Più vincitori in archivio', (a, b) => b.k - a.k], t: ['Nome A-Z', (a, b) => a.n.localeCompare(b.n, 'it')] }
  },
  criterio: { nome: 'Criterio e lacune' }
};
const sel = Object.fromEntries(Object.keys(F).map(k => [k, new Set()]));
const solo = {}, ordine = {};
let vista = 'vincitori', cur = VISTE.vincitori, limite = {}, cercaIn = {}, mostra = PAGINA;
for (const k in VISTE) solo[k] = !!VISTE[k].principale;

const annoMin = Math.min(...vincitori.map(v => v.y));
$('#sotto').textContent = num(vincitori.length) + ' vincitori di ' + premi.length + ' premi per videogiochi, giochi da tavolo, fumetti e libri, dal ' + annoMin + ' a oggi. Aggiornato al ' + DATI.agg.split('-').reverse().join('/') + '.';

function azzera() { for (const k in sel) sel[k].clear(); for (const k in VISTE) solo[k] = !!VISTE[k].principale; limite = {}; cercaIn = {}; mostra = PAGINA; $('#q').value = ''; }
const attivi = () => cur.filtri.filter(k => sel[k].size);
const testo = v => v.h || (v.h = semplice(v.p ? [v.t, v.o ? v.o.t : '', v.au, v.ed, v.cat, v.pre].join(' ') : [v.n, v.pa, v.nota, v.chi].join(' ')));
const ha = (v, k) => Array.isArray(v[k]) ? v[k].some(x => sel[k].has(x)) : sel[k].has(v[k]);

// un solo passaggio: chi supera tutto, e per ogni gruppo i conteggi senza contare quel gruppo
function calcola() {
  const ks = attivi(), q = semplice($('#q').value.trim()).split(/\s+/).filter(Boolean), s = solo[vista];
  const ok = [], conti = Object.fromEntries(cur.filtri.map(k => [k, new Map()])), tot = Object.fromEntries(cur.filtri.map(k => [k, new Set()]));
  const piu = (m, x) => m.set(x, (m.get(x) || 0) + 1);
  let nascosti = 0;
  for (const v of cur.voci) {
    for (const k of cur.filtri) if (Array.isArray(v[k])) v[k].forEach(x => tot[k].add(x)); else tot[k].add(v[k]);
    if (vista === 'opere' && !v.o) continue;
    let manca = null, no = 0;
    for (const k of ks) if (!ha(v, k)) { manca = k; if (++no > 1) break; }
    if (no > 1 || (q.length && !q.every(w => testo(v).includes(w)))) continue;
    if (s && !v.m) { if (!no) nascosti++; continue; }
    if (!no) ok.push(v);
    for (const k of no ? [manca] : cur.filtri) Array.isArray(v[k]) ? v[k].forEach(x => piu(conti[k], x)) : piu(conti[k], v[k]);
  }
  return { ok, conti, tot, nascosti };
}

function gruppo(k, ris) { // nello stesso gruppo basta un filtro, tra gruppi diversi servono tutti
  const f = F[k], c = ris.conti[k], n = x => c.get(x) || 0;
  let nomi = f.ordine ? f.ordine.filter(x => ris.tot[k].has(x)) : [...ris.tot[k]].filter(x => n(x) || sel[k].has(x));
  if (f.anni) nomi.sort((a, b) => k === 'y' ? b - a : b.localeCompare(a));
  else if (f.premi) nomi.sort((a, b) => ordinePremi.get(a) - ordinePremi.get(b));
  else if (!f.ordine) nomi.sort((a, b) => n(b) - n(a) || a.localeCompare(b, 'it'));
  if (ris.tot[k].size < 2) return null;
  const d = el('div', 'fg'), valori = el('div', 'valori'); metti(d, el('b', '', f.nome), valori);
  let campo;
  if (f.cerca && nomi.length > CORTI + 2) {
    campo = el('input'); campo.type = 'search'; campo.value = cercaIn[k] || ''; campo.placeholder = 'Cerca ' + f.nome.toLowerCase(); campo.setAttribute('aria-label', campo.placeholder);
    campo.addEventListener('input', () => { cercaIn[k] = campo.value; delete limite[k]; riempi(); });
  }
  const scegli = (x, fuoco) => { sel[k].has(x) ? sel[k].delete(x) : sel[k].add(x); cercaIn[k] = ''; mostra = PAGINA; disegna(fuoco); };
  const riempi = () => {
    const q = semplice(cercaIn[k] || '').split(/\s+/).filter(Boolean);
    const trovati = q.length ? nomi.filter(x => sel[k].has(x) || q.every(w => semplice(String(x)).includes(w))) : nomi;
    const max = f.ordine || k === 'dec' || trovati.length <= CORTI + 2 ? Infinity : limite[k] || CORTI;
    for (const x of [...valori.childNodes]) if (x !== campo) x.remove(); // il campo resta dov'è, col cursore
    if (k === 'y' && sel.y.size === 1) { // un anno solo: ◀ ▶ passano al vicino
      const [y] = sel.y, i = nomi.indexOf(y);
      for (const [seg, j, nome] of [['◀', i + 1, 'Anno precedente'], ['▶', i - 1, 'Anno successivo']]) {
        const b = btn('freccia', seg, () => { sel.y.clear(); sel.y.add(nomi[j]); mostra = PAGINA; disegna('fr' + seg); });
        b.setAttribute('aria-label', nome); b.dataset.k = 'fr' + seg; b.disabled = nomi[j] == null; metti(valori, b);
      }
    }
    trovati.forEach((x, i) => {
      if (i >= max && !sel[k].has(x)) return;
      const b = btn('chip' + (f.oro ? ' lista' : ''), null, () => scegli(x, k + x)); b.dataset.k = k + x; b.setAttribute('aria-pressed', sel[k].has(x));
      if (k === 'imp' || f.premi) { const p = el('i'); p.style.background = COLORE(f.premi ? livelloDi.get(x) : LIVELLI.indexOf(x)); metti(b, p); }
      metti(b, String(x), el('small', '', num(n(x)))); metti(valori, b);
    });
    if (!trovati.length) metti(valori, el('span', 'niente', 'Nessun nome trovato.'));
    const piu = (t, m) => { const b = btn('piu', t, () => { limite[k] = m; disegna('piu' + k); }); b.dataset.k = 'piu' + k; metti(valori, b); };
    if (trovati.length > max) piu(trovati.length <= PASSO + CORTI ? 'Mostra tutti (' + trovati.length + ')' : 'Mostra altri (' + num(trovati.length - max) + ')', max + PASSO);
    else if (max > CORTI && max < Infinity) piu('Mostra meno', CORTI);
  };
  if (campo) metti(valori, campo);
  riempi();
  return d;
}
const ordinePremi = new Map(premi.map(p => [p.n, p.i])), livelloDi = new Map(premi.map(p => [p.n, p.lv]));

function categorie() {
  const d = el('div', 'fg'), valori = el('div', 'valori'); metti(d, el('b', '', 'Categorie'), valori);
  for (const [v, t] of [[true, 'Solo la principale'], [false, 'Tutte le categorie']]) {
    const b = btn('chip lista', t, () => { solo[vista] = v; mostra = PAGINA; disegna('cat' + v); }); b.dataset.k = 'cat' + v; b.setAttribute('aria-pressed', solo[vista] === v); metti(valori, b);
  }
  return d;
}

let ultimo;
function disegna(fuoco) {
  const f = $('#filtri'), ris = ultimo = calcola();
  f.replaceChildren(...[cur.principale == null ? null : categorie(), ...cur.filtri.map(k => prova('filtro ' + F[k].nome, () => gruppo(k, ris)))].filter(Boolean));
  if (fuoco) { const b = [...f.querySelectorAll('button')].find(x => x.dataset.k === fuoco); if (b) b.focus({ preventScroll: true }); }
  const n = attivi().reduce((n, k) => n + sel[k].size, 0) + (solo[vista] !== !!cur.principale), aperto = f.classList.contains('aperti');
  $('#pulisci').hidden = !n && !$('#q').value;
  $('#apriFiltri').textContent = (aperto ? 'Chiudi filtri' : 'Filtri') + (n ? ' · ' + n : '');
  $('#apriFiltri').setAttribute('aria-expanded', aperto);
  prova('elenco', elenco);
}

const wiki = l => { const i = l.indexOf(':'); return 'https://' + l.slice(0, i) + '.wikipedia.org/wiki/' + encodeURIComponent(l.slice(i + 1).replace(/ /g, '_')).replace(/%2F/g, '/'); };
const fuori = (cls, txt, url) => { const a = el('a', cls, txt); a.href = url; a.target = '_blank'; a.rel = 'noopener'; return a; };
const titolo = v => v.o ? btn('t', v.t, () => vai('opera/' + v.o.id)) : v.l ? fuori('t', v.t, wiki(v.l)) : el('span', 't', v.t);
const nomePremio = p => { const b = btn('pr', p.n, () => vai('premio/' + p.id)); b.style.setProperty('--c', COLORE(p.lv)); return b; };
const livello = p => { const s = el('span', 'liv', p.imp + ' · ' + p.pt[4] + '/15'); s.style.setProperty('--c', COLORE(p.lv)); return s; };
const chiFatto = v => [v.au, v.ed].filter((x, i, a) => x && x !== v.t && a.indexOf(x) === i).join(' · ');
const anni = p => p.d + '–' + (p.f || 'oggi');

// tutta la carta si apre, non solo il titolo; link e pulsanti interni restano indipendenti
function apribile(c, h) {
  c.classList.add('apre');
  c.addEventListener('click', e => { if (!e.target.closest('a,button') && !String(getSelection())) vai(h); });
  return c;
}
function cartaVincitore(v) {
  const c = el('div', 'card'); c.style.setProperty('--c', COLORE(v.p.lv));
  metti(c, titolo(v));
  const s = chiFatto(v); if (s) metti(c, el('div', 's', s));
  if (v.n) metti(c, el('div', 'm', v.n));
  metti(c, nomePremio(v.p), el('div', 'm', [v.cat, v.y, v.amb].join(' · ')));
  return apribile(c, v.o ? 'opera/' + v.o.id : 'premio/' + v.p.id);
}
function cartaPremio(p) {
  const c = el('div', 'card'); c.style.setProperty('--c', COLORE(p.lv));
  metti(c, btn('t', p.n, () => vai('premio/' + p.id)), el('div', 'm', [p.pa, anni(p), num(p.k) + (p.k === 1 ? ' vincitore' : ' vincitori')].join(' · ')), el('div', 's', p.nota));
  const t = el('div', 'tags'); metti(t, livello(p)); for (const a of p.amb) metti(t, el('span', 'g', a)); metti(c, t);
  return apribile(c, 'premio/' + p.id);
}
function classifica(ok) {
  const m = new Map();
  for (const v of ok) { let x = m.get(v.o); if (!x) m.set(v.o, x = { o: v.o, n: 0, premi: new Set() }); x.n++; x.premi.add(v.p); }
  for (const x of m.values()) { x.pr = x.premi.size; x.peso = 0; for (const p of x.premi) x.peso += p.pt[4]; }
  return [...m.values()];
}
function cartaOpera(x, i) {
  const c = el('div', 'card riga'), d = el('div'), pr = [...x.premi].sort((a, b) => a.i - b.i);
  metti(d, btn('t', x.o.t, () => vai('opera/' + x.o.id)), el('div', 'm', 'Peso ' + x.peso + ' · ' + x.pr + (x.pr === 1 ? ' premio' : ' premi diversi') + ' · ' + x.n + (x.n === 1 ? ' vittoria' : ' vittorie')));
  metti(d, el('div', 's', pr.slice(0, 4).map(p => p.n).join(', ') + (pr.length > 4 ? ' e altri ' + (pr.length - 4) : '')), el('div', 'm', x.o.amb));
  c.style.flexDirection = 'row'; metti(c, el('div', 'pos', i + 1), d);
  return apribile(c, 'opera/' + x.o.id);
}

function elenco() {
  const L = $('#lista'), conta = $('#conta'), o = $('#ord').value, ord = cur.ordini[o][1]; L.replaceChildren(); conta.replaceChildren();
  let r = ultimo.ok;
  if (vista === 'opere') {
    r = classifica(r).sort((a, b) => ord(a, b) || a.o.t.localeCompare(b.o.t, 'it'));
    metti(conta, num(r.length) + ' opere con almeno due vittorie in archivio');
    r.slice(0, mostra).forEach((x, i) => metti(L, cartaOpera(x, i)));
  } else if (vista === 'premi') {
    r = [...r].sort(ord);
    metti(conta, r.length + ' premi' + (r.length < premi.length ? ' su ' + premi.length : ''));
    let g;
    for (const p of r) { if (o === 'i' && p.lv !== g) { g = p.lv; const h = el('h2', '', 'Importanza ' + p.imp.toLowerCase()); h.style.color = COLORE(g); metti(h, el('small', '', r.filter(x => x.lv === g).length + ' premi')); metti(L, h); } metti(L, cartaPremio(p)); }
  } else {
    r = [...r].sort(ord);
    metti(conta, num(r.length) + (r.length === 1 ? ' vincitore' : ' vincitori') + (solo[vista] ? ' nella categoria principale' : ''));
    if (ultimo.nascosti) metti(conta, ' ', btn('piu', 'Mostra anche ' + num(ultimo.nascosti) + ' nelle altre categorie', () => { solo[vista] = false; disegna(); }));
    const n = new Map(); if (o === 'y' || o === 'v') for (const v of r) n.set(v.y, (n.get(v.y) || 0) + 1);
    let g;
    for (const v of r.slice(0, mostra)) { if (n.size && v.y !== g) { g = v.y; const h = el('h2', '', g); metti(h, el('small', '', num(n.get(g)))); metti(L, h); } metti(L, cartaVincitore(v)); }
  }
  if (!r.length) metti(L, el('div', 'vuoto', 'Nessun risultato con questi filtri.'));
  $('#altri').hidden = vista === 'premi' || r.length <= mostra;
}

// ---- schede
const riga = (...celle) => { const tr = el('tr'); for (const [cls, x] of celle) { const td = el('td', cls); metti(td, ...[].concat(x).filter(y => y != null && y !== '')); metti(tr, td); } return tr; };
function tabella(testa, righe) { const w = el('div', 'tw'), t = el('table'), h = el('tr'); for (const x of testa) metti(h, el('th', '', x)); const b = el('tbody'); metti(b, ...righe); const th = el('thead'); metti(th, h); metti(t, th, b); metti(w, t); return w; }
const punti = p => {
  const [d, w, g, r] = p.pt;
  return tabella(['Voce', 'Punti', 'Perché'], [
    riga(['', 'Durata'], ['p', d + '/3'], ['', 'Dal ' + p.d + (p.f ? ' al ' + p.f : ' a oggi') + ': ' + p.dur + (p.dur === 1 ? ' anno' : ' anni')]),
    riga(['', 'Portata'], ['p', w + '/3'], ['', p.ling ? 'Voce su Wikipedia in ' + p.ling + (p.ling === 1 ? ' lingua' : ' lingue') : 'Nessuna voce propria su Wikipedia']),
    riga(['', 'Chi decide'], ['p', g + '/3'], ['', CHI[p.cd] + ': ' + p.chi.charAt(0).toLowerCase() + p.chi.slice(1)]),
    riga(['', 'Riferimento (vale doppio)'], ['p', r * 2 + '/6'], ['', RIF[r]]),
    riga(['', el('b', '', 'Totale')], ['p', p.pt[4] + '/15'], ['', 'Importanza ' + p.imp.toLowerCase()])
  ]);
};
const RIF = ['Locale o di nicchia', 'Conosciuto, ma laterale', 'Riferimento di un paese o di un genere', 'Riferimento dell’intero settore o di una delle grandi scuole'];

function schedaPremio(p) {
  const S = $('#scheda'), v = vincitori.filter(x => x.p === p), main = v.filter(x => x.m), tutte = { on: !main.length };
  const d = el('div', 'dati'); metti(d, livello(p), el('span', '', p.pa), el('span', '', anni(p)), el('span', '', p.amb.join(', ')));
  const link = el('p', 'dati'); metti(link, 'Fonti:');
  if (p.u) metti(link, fuori('', 'sito ufficiale', p.u));
  for (const w of p.w) metti(link, fuori('', 'Wikipedia (' + w.slice(0, w.indexOf(':')) + '), ' + w.slice(w.indexOf(':') + 1), wiki(w)));
  const albo = el('div');
  const disegnaAlbo = () => {
    const r = (tutte.on ? v : main).slice().sort(perAnno); let y;
    const h = el('h3', '', tutte.on ? 'Tutti i vincitori' : 'Albo d’oro, categoria principale'), righe = r.map(x => { const a = x.y === y ? '' : y = x.y, s = [chiFatto(x), x.n].filter(Boolean).join(' · '); return riga(['a', String(a)], ['', [titolo(x), s && el('small', '', s)]], ['', x.cat]); });
    const c = el('p'); if (main.length && main.length < v.length) metti(c, btn('oro', tutte.on ? 'Solo la categoria principale' : 'Mostra tutte le categorie (' + num(v.length) + ' vincitori)', () => { tutte.on = !tutte.on; disegnaAlbo(); }));
    const nota = main.length ? null : el('p', 'nota', 'Questo premio non ha una categoria principale: sono tutte alla pari.');
    albo.replaceChildren(...[h, nota, c, tabella(['Anno', 'Vincitore', 'Categoria'], righe)].filter(Boolean));
  };
  disegnaAlbo();
  S.replaceChildren(el('h2', '', p.n), d, el('p', '', p.nota), link, btn('oro', 'Filtra i vincitori di questo premio', () => { azzera(); sel.pre.add(p.n); vai('vincitori'); }), el('h3', '', 'Perché questa importanza'), punti(p), albo);
  if (p.y[2] < p.y[1] - p.y[0] + 1) metti(albo, el('p', 'nota', 'In archivio ' + p.y[2] + ' edizioni tra il ' + p.y[0] + ' e il ' + p.y[1] + ': negli altri anni il premio non è stato assegnato o la fonte non riporta i vincitori.'));
}
function schedaOpera(o) {
  const S = $('#scheda'), r = o.r.slice().sort((a, b) => a.p.i - b.p.i || a.y - b.y || b.m - a.m), pr = new Set(r.map(v => v.p)), l = r.find(v => v.l && v.l.startsWith('it:')) || r.find(v => v.l);
  const au = [...new Set(r.map(v => v.au).filter(Boolean))].sort((a, b) => r.filter(v => v.au === b).length - r.filter(v => v.au === a).length)[0];
  const altri = [...new Set(r.map(v => v.t))].filter(t => semplice(t) !== semplice(o.t));
  const d = el('div', 'dati'); metti(d, el('span', '', o.amb), au ? el('span', '', au) : '', el('span', '', pr.size + (pr.size === 1 ? ' premio' : ' premi diversi') + ', ' + r.length + ' vittorie')); if (l) metti(d, fuori('', 'Wikipedia', wiki(l.l)));
  S.replaceChildren(el('h2', '', o.t), d);
  if (altri.length) metti(S, el('p', 'nota', 'Nelle fonti anche come: ' + altri.slice(0, 8).join('; ') + (altri.length > 8 ? ' e altri' : '') + '.'));
  let u; metti(S, tabella(['Anno', 'Premio', 'Categoria'], r.map(v => { const x = v.p === u ? '' : nomePremio(u = v.p); return riga(['a', String(v.y)], ['', x], ['', [v.cat, v.n && el('small', '', v.n)]]); })));
}
function schedaCriterio() {
  const S = $('#scheda'), T = document.createElement('template'), cont = LIVELLI.map((_, i) => premi.filter(p => p.lv === i).length);
  T.innerHTML = CRITERIO; S.replaceChildren(T.content);
  metti(S.querySelector('#livelli'), tabella(['Livello', 'Punti', 'Premi', 'Esempi'], LIVELLI.map((x, i) => { const b = el('b', '', x); b.style.color = COLORE(i); return riga(['', b], ['p', ['12–15', '8–11', '5–7', '0–4'][i]], ['', String(cont[i])], ['', AMBITI.flatMap(a => premi.filter(p => p.lv === i && p.amb.includes(a)).slice(0, 2)).filter((p, j, r) => r.indexOf(p) === j).map(p => p.n).join(', ')]); })));
}

// ---- navigazione: #vincitori, #opere, #premi, #criterio, #premio/<id>, #opera/<id>
function tabs(attiva) {
  $('#tabs').replaceChildren(...Object.keys(VISTE).map(k => { const b = btn('tab', VISTE[k].nome, () => vai(k)); b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', k === attiva); return b; }));
  const a = $('#tabs [aria-selected="true"]'); if (a) $('#tabs').scrollLeft = a.offsetLeft - $('#tabs').offsetLeft - 40;
}
function vai(h) { NAV.sync('#' + h); apri(); scrollTo(0, 0); }
function apri() {
  let [h, id] = decodeURIComponent(location.hash.slice(1)).split('/');
  const p = h === 'premio' && premioDa.get(id), o = h === 'opera' && operaDa.get(id), scheda = p || o || h === 'criterio';
  if (!scheda && !(VISTE[h] && VISTE[h].voci)) h = 'vincitori';
  $('#vista').hidden = !!scheda; $('#scheda').hidden = !scheda;
  tabs(p ? 'premi' : o ? 'opere' : h);
  if (scheda) { $('#pulisci').hidden = true; p ? schedaPremio(p) : o ? schedaOpera(o) : schedaCriterio(); document.title = (p ? p.n : o ? o.t : 'Criterio e lacune') + ' · Premi'; return; }
  document.title = 'Premi giochi, boardgame, fumetti e libri';
  if (h !== vista) mostra = PAGINA;
  vista = h; cur = VISTE[h];
  $('#nota').textContent = cur.nota; $('#q').placeholder = cur.cerca;
  const s = $('#ord'); s.replaceChildren(...Object.entries(cur.ordini).map(([k, x]) => new Option(x[0], k))); if (ordine[h]) s.value = ordine[h];
  disegna();
}
$('#apriFiltri').addEventListener('click', () => { $('#filtri').classList.toggle('aperti'); disegna(); });
let attesa; $('#q').addEventListener('input', () => { clearTimeout(attesa); attesa = setTimeout(() => { mostra = PAGINA; disegna(); }, 120); });
$('#ord').addEventListener('change', () => { ordine[vista] = $('#ord').value; mostra = PAGINA; elenco(); });
$('#altri').addEventListener('click', () => { mostra += 240; elenco(); });
$('#pulisci').addEventListener('click', () => { azzera(); disegna(); });
addEventListener('popstate', apri);

const CRITERIO = `
<h2>Come è stabilita l’importanza</h2>
<p>Nessuna fonte ordina premi così diversi, quindi la graduatoria è costruita qui, con un punteggio da 0 a 15 uguale per tutti. Ogni scheda mostra i punti voce per voce, così puoi contestarli.</p>
<ul>
<li><b>Durata, fino a 3 punti.</b> 3 da trent’anni in su, 2 da quindici, 1 da cinque, 0 sotto. Conta dal primo anno all’ultima edizione.</li>
<li><b>Portata, fino a 3 punti.</b> In quante lingue esiste la voce del premio su Wikipedia: 3 da quindici in su, 2 da sette, 1 da tre, 0 sotto. Misura quanto il premio è conosciuto fuori dal suo paese.</li>
<li><b>Chi decide, fino a 3 punti.</b> 3 se votano i professionisti del settore, 2 se decide una giuria o la critica, 1 se decidono i lettori, i giocatori, il pubblico o la redazione di una sola testata. Il filtro «Chi decide» tiene separati i premi votati dai lettori (Goodreads, Goncourt des lycéens, Strega Giovani) da quelli scelti da una redazione, come i dieci libri dell’anno del New York Times.</li>
<li><b>Riferimento, fino a 3 punti che valgono doppio.</b> 3 se è il riferimento di tutto il settore o di una delle grandi scuole (Stati Uniti, area francese, Giappone, Germania, Italia), 2 se lo è per un paese o un genere, 1 se è conosciuto ma laterale, 0 se è locale o di nicchia.</li>
</ul>
<div id="livelli"></div>
<p>Le prime tre voci si calcolano. La quarta è un giudizio, basato su quello che le fonti dicono del premio, ed è quella che pesa di più: è il punto debole del criterio. The Game Awards, per esempio, arriva al livello massimo con 12 punti e non di più perché esiste solo dal 2014. La durata premia i premi vecchi, la portata quelli conosciuti all’estero: un premio nazionale serio come il Grand prix de la critique resta un gradino sotto anche per questo. Tra i libri il limite è lo stesso: la portata su Wikipedia favorisce i premi in inglese.</p>
<h3>Come sono contati gli anni</h3>
<ul>
<li>L’anno è quello in cui il premio è stato assegnato: il GOTY dei D.I.C.E. del 2024 va a un gioco del 2023.</li>
<li>Fanno eccezione i giochi dell’anno delle riviste, i Famitsu, gli XYZZY e gli Alley Awards, che portano l’anno delle opere premiate.</li>
<li>Tra i libri, Nebula, BSFA, Bram Stoker, National Book Critics Circle, Agatha, Los Angeles Times, T. S. Eliot e Costa usano l’anno ufficiale dell’edizione, anche se la consegna è nei primi mesi di quello dopo. Il Prix du Quai des Orfèvres porta l’anno successivo alla consegna: per questo c’è già il 2027. I premi Hugo retrospettivi stanno nell’anno a cui si riferiscono.</li>
<li>Kono Manga ga Sugoi! usa l’anno dell’edizione, che esce a dicembre dell’anno prima: per questo c’è già il 2027.</li>
<li>Ci sono solo i vincitori, non i candidati e non i secondi posti.</li>
</ul>
<h3>Libri: che cosa c’è</h3>
<p>Premi letterari di ogni genere: narrativa, saggistica, poesia, ragazzi, fantascienza, giallo, rosa, traduzione, e i premi alla carriera come il Nobel. Quando un premio va a un autore e non a un libro, il vincitore è l’autore. Il National Book Award è della National Book Foundation e lo decide una giuria; i dieci libri dell’anno del New York Times li sceglie la redazione della Book Review: sono due voci distinte.</p>
<h3>Fonti</h3>
<p>Wikipedia, scegliendo per ogni premio la lingua con l’albo più completo, scegliendo per ogni premio l’edizione con l’albo più completo, più i siti ufficiali dei premi quando la voce era incompleta. Le fonti di ogni premio sono nella sua scheda. I nomi delle categorie sono quelli originali; il filtro «Tipo di categoria» li raggruppa in italiano con regole automatiche, quindi qualche assegnazione può essere sbagliata. Le opere con titoli diversi nelle varie lingue sono unite con Wikidata: dove manca il collegamento, la stessa opera può comparire due volte in classifica.</p>
<h3>Come si aggiorna</h3>
<p>Ogni martedì uno script rilegge le fonti e aggiunge i nuovi vincitori. Gli anni già chiusi restano come sono, e le novità dubbie (candidati scambiati per vincitori, pagine che hanno cambiato forma) restano fuori finché non sono controllate a mano. L’importanza dei premi non cambia da sola.</p>
<h3>Che cosa manca</h3>
<ul>
<li><b>Videogiochi.</b> Golden Joystick 1995–96 e 1998–2001 (senza cerimonia o senza elenco), Steam Awards 2016–17 senza gioco dell’anno, Canadian Game Awards 2017–19 e 2024.</li>
<li><b>Giochi da tavolo.</b> Origins Awards 2019–21, Mensa Select 2020, Gioco dell’Anno 2000–12 (premio fermo). La categoria «imprezowa» della Gra Roku 2025 non è riportata. boardgameoftheyear.org per il 2026 vota fino ad aprile 2027.</li>
<li><b>Fumetti.</b> Eisner 1990 (non assegnati), Harvey 2017, Prix Saint-Michel 1987–2000, Micheluzzi 1999 e 2021, Lulu dopo il 2007, Prix Uderzo 2008–20, Japan Cartoonists Association 2006–07, Media Arts Festival 2016, Troféu HQ Mix 2024–25 parziale. Angoulême 2026 è stato annullato: ci sono solo i premi assegnati comunque. Il Grand prix de l’Imaginaire copre solo gli anni in cui aveva una categoria per il fumetto con l’albo disponibile, 2010–14.</li>
<li><b>Libri.</b> Premio dei Lettori 2021–22, Acqui dopo il 2021, Cortina 2020, Hammett 2023, Libris 2023, Bol’šaja kniga 2019, Yomiuri 2018, Kafka 2021. Le liste del New York Times partono dal 1998 e fino al 2003 non hanno sempre dieci titoli.</li>
<li><b>Premi letterari esclusi</b> perché senza un albo utilizzabile: British Book Awards, premio dell’Unione europea per la letteratura, Lambda, LericiPea, Frignano, Carlo Levi, Nonino, premio Italia di fantascienza, Library of Congress Prize, America Award, Jabuti per i libri.</li>
<li><b>Premi noti ma senza un albo utilizzabile</b>, quindi esclusi: Ledger Award, Premio de la Crítica (Dolmen), Web Cartoonists’ Choice, Cybils, SFERA, Inkpot, Golden Comic Awards di Taiwan, Prêmio Ludopedia, premi Tezuka e Akatsuka per esordienti.</li>
<li><b>Controlli.</b> I vincitori principali di 166 premi, tra i più importanti, sono stati confrontati con le pagine di Wikipedia in altre lingue; il resto è stato verificato a campione. Su oltre quarantamila righe qualche errore di trascrizione resta.</li>
</ul>`;
apri();
