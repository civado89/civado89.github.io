"""Costruisce serie-a-calcio-archivio/index.html partendo dalla pagina Champions (grafica PR 3):
stessa interfaccia, testi e risultati adattati al campionato (classifica ufficiale e tabellone)."""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from comune import J


def strip_literal(s, key):
    i = s.find(key); j = i + len(key)
    _, e = json.JSONDecoder().raw_decode(s, j)
    return s[:j] + '@@' + key + '@@' + s[e:]


def R(s, a, b, count=1):
    if a not in s: raise SystemExit('manca nel modello: ' + a[:80])
    return s.replace(a, b) if count == 0 else s.replace(a, b, count)


def build(template_html, data, club, gen, gaps, nch, out):
    s = open(template_html, encoding='utf-8').read()
    for k in ('let DATA=', 'const CLUB='): s = strip_literal(s, k)
    s = re.sub(r'const GEN="[^"]*";', 'const GEN=@@GEN@@;', s)
    s = re.sub(r'const GAPS="(?:[^"\\]|\\.)*";', 'const GAPS=@@GAPS@@;', s)
    s = re.sub(r'NCH=\d+', 'NCH=' + str(nch), s)
    # ---- testata e legenda
    s = R(s, '<title>Champions League — Archivio formazioni</title>', '<title>Serie A — Archivio formazioni</title>')
    s = R(s, '<h1 class="title">Champions League · Archivio formazioni</h1>', '<h1 class="title">Serie A · Archivio formazioni</h1>')
    s = re.sub(r'<span><b>Esito</b>.*?= turno in cui la squadra è uscita</span>',
               '<span><b>Esito</b> <span class="badge C">Scudetto</span> <span class="badge L">Champions</span> <span class="badge Q">Prelim. Champions</span> <span class="badge E">Europa League / Coppa UEFA</span> <span class="badge K">Conference</span> <span class="badge S">Spareggio</span> <span class="badge R">Retrocessa</span> = piazzamento finale in classifica (zona europea com\'era quell\'anno)</span>', s, flags=re.S)
    s = R(s, '🏆 = Champions League vinte nel periodo', '🏆 = scudetti vinti nel periodo')
    s = R(s, '(data della prima o ultima convocazione in Champions)', '(data della prima o ultima convocazione in campionato)')
    s = R(s, '.badge.SF{background:var(--amber-tint);color:var(--amber)}.badge.QF,.badge.R16,.badge.KPO{background:var(--teal-tint);color:var(--teal)}',
          '.badge.L{background:var(--teal);color:#fff}.badge.Q,.badge.E,.badge.K{background:var(--teal-tint);color:var(--teal)}.badge.S{background:var(--amber-tint);color:var(--amber)}.badge.R{background:#f3e3e3;color:#a33a3a}.badge.M{background:#e8ebf0;color:var(--ink-2)}'
          '.tbl tr.zL td:first-child{box-shadow:inset 3px 0 0 var(--teal)}.tbl tr.zQ td:first-child,.tbl tr.zE td:first-child,.tbl tr.zK td:first-child{box-shadow:inset 3px 0 0 #8fcfc5}.tbl tr.zR td:first-child{box-shadow:inset 3px 0 0 #c96a6a}.tbl tr.zS td:first-child{box-shadow:inset 3px 0 0 var(--amber)}'
          '.grid20{border-collapse:collapse;font-size:11.5px;background:var(--paper)}.grid20 th,.grid20 td{border:1px solid var(--line);padding:3px 4px;text-align:center;white-space:nowrap}.grid20 th.v{writing-mode:vertical-rl;transform:rotate(180deg);font-weight:600;color:var(--ink-2);padding:6px 2px}.grid20 td.x{background:#eef0f3}.grid20 th.h{text-align:left;font-weight:600;color:var(--ink-2)}.grid20 tr.me th.h,.grid20 td.me{background:var(--orange-tint)}')
    # ---- fonti
    s = re.sub(r'<p><b>Fonti\.</b>.*?</p>',
               '<p><b>Fonti.</b> Dal 2001-02: API pubblica di ESPN (site.api.espn.com) per calendario e risultati, formazione di ogni partita con titolari e panchina, sostituzioni, gol e cartellini con il minuto (da cui sono calcolati i minuti giocati), ruolo dei giocatori e, dal 2008-09 circa, modulo e posizione in campo di ogni titolare; classifica ufficiale con le penalizzazioni; scheda del giocatore (nascita, nazionalità, altezza). Dal 2001-02 al 2006-07 titolari, panchina, cambi, gol e cartellini vengono da Global Sports Archive, più vicino di ESPN alle presenze indicate da Wikipedia; dal 2007-08 al 2011-12 le distinte ESPN vuote o incomplete sono completate con Foot Mercato e Global Sports Archive. Moduli: 2008-09 dalle posizioni in campo dello European Soccer Database; 2001-2008 dai tabellini di asromaultras.org, asrtalenti.altervista.org, manicomioblucerchiato.it, laziowiki.org, parma1913.com, storiainter.com, archiviotoro.it, magliarossonera.it e Wikinotizie. Dal 1995-96 al 2000-01: Transfermarkt, formazione di ogni partita con modulo e posizione in campo, panchina, sostituzioni e gol al minuto, cartellini (senza minuto), allenatore, con le poche distinte vuote prese da calcio-seriea.net; classifica calcolata dai risultati. Allenatori per giornata: voci «Serie A AAAA-AAAA» di it.wikipedia. Carriere complete: Wikipedia in inglese (tabelle «Career statistics»: campionato, coppe nazionali, coppe europee, altre, nazionale), in mancanza Wikipedia in italiano; giocatori abbinati a Wikidata con l\'ID ESPN o Transfermarkt, o con data di nascita e cognome.</p>', s, count=1, flags=re.S)
    s = re.sub(r'<p><b>Come è costruita la formazione tipo\.</b>.*?</p>',
               '<p><b>Come è costruita la formazione tipo.</b> Il modulo tipo è quello schierato più spesso. Dove ESPN dà modulo e posizioni di gara, ogni ruolo del modulo tipo è una posizione (per esempio terzino destro, mediano, trequartista) e ogni partenza da titolare viene assegnata al ruolo corrispondente; l\'undici è la combinazione che massimizza le partenze di ciascuno nel proprio ruolo, poi i minuti medi, e in caso di dubbio premia chi partiva titolare nell\'ultimo terzo di stagione. Dal 2001-02 al 2007-08 il modulo di una gara è quello dichiarato da un tabellino oppure è ricostruito dall\'ordine dei nomi e dalle posizioni abituali dei giocatori: la ricostruzione è tenuta solo se la certezza stimata supera l\'80%, e la squadra è mostrata con i moduli solo se così si copre almeno metà delle gare. Per le altre il modulo conta difensori, centrocampisti e attaccanti schierati secondo il reparto del giocatore in quella stagione (ESPN, corretto con Wikipedia e Wikidata dove è sbagliato). Sono considerati per i ruoli solo i giocatori con almeno il 30% delle gare giocate o da titolare. I moduli ESPN con cinque linee sono ricondotti a quelli più comuni (per esempio 4-1-2-1-2 = 4-3-1-2).</p>', s, count=1, flags=re.S)
    # ---- costanti dei piazzamenti e delle fasi
    s = re.sub(r"const RESS=\{[^}]*\};", "const RESS={C:'Scudetto',L:'Champions',Q:'Prelim. CL',E:'Europa',K:'Conference',S:'Spareggio',R:'Retrocessa',M:''};", s)
    s = re.sub(r"const RES=\{[^}]*\};", "const RES={C:'Campione d\\'Italia',L:'Qualificata in Champions League',Q:'Preliminari di Champions League',E:'Qualificata in Europa League / Coppa UEFA',K:'Qualificata in Conference League',S:'Spareggio',R:'Retrocessa',M:''};", s)
    s = re.sub(r"const STN=\{[^}]*\};", "const STN={A:'Andata',R:'Ritorno'};", s)
    s = R(s, "const PHN={G:'Fase a gironi / campionato',KO:'Fase a eliminazione'},PHO=['G','KO'];", "const PHN={A:'Girone d\\'andata',R:'Girone di ritorno'},PHO=['A','R'];")
    s = R(s, "const ict=n=>n?`<span class=\"tro\" title=\"Champions League vinte\">", "const ict=n=>n?`<span class=\"tro\" title=\"Scudetti vinti\">")
    s = R(s, "<option value=\"\">Tutta la Champions</option>", "<option value=\"\">Tutto il campionato</option>")
    # badge di piazzamento: posizione per chi non ha zona
    s = R(s, "const vnp=V=>`${V.w}-${V.d}-${V.l}`;", "const vnp=V=>`${V.w}-${V.d}-${V.l}`;\nconst badge=t=>t.r?`<span class=\"badge ${t.r}\">${t.pos?t.pos+'° ':''}${RESS[t.r]||''}</span>`:(t.pos?`<span class=\"badge M\">${t.pos}°</span>`:'');")
    s = s.replace("<span class=\"badge ${t.r}\">${RESS[t.r]||''}</span>", "${badge(t)}")
    s = R(s, "${t.r?`<span class=\"badge ${t.r}\">${RES[t.r]||''}</span> · `:''}", "${t.pos?`${badge(t)}${RES[t.r]?' '+RES[t.r]:''} · `:''}")
    # ---- testi Champions/UEFA nell'interfaccia
    rep = [
        ("' · tutte quelle passate per la fase finale, in ordine alfabetico'", "' · tutte quelle passate per la Serie A, in ordine alfabetico'"),
        ("Moduli e ruoli dalle posizioni in campo delle formazioni ufficiali UEFA. Clicca un modulo per vedere la formazione schierata con quello.", "Moduli e ruoli dalle posizioni in campo delle formazioni '+(DATA[S].c<'C2002'?'Transfermarkt':'ESPN')+'. Clicca un modulo per vedere la formazione schierata con quello."),
        ("Per questa stagione l\\'UEFA non dà le posizioni in campo: il modulo conta difensori, centrocampisti e attaccanti schierati secondo il reparto UEFA del giocatore", "Per questa stagione ESPN non dà le posizioni in campo: il modulo conta difensori, centrocampisti e attaccanti schierati secondo il reparto del giocatore"),
        ("Per questa stagione ESPN non dà le posizioni in campo: il modulo conta", "Per questa squadra i moduli di gara non sono noti con certezza sufficiente: quello indicato conta"),
        ("'Moduli e ruoli dalle posizioni in campo delle formazioni '+(DATA[S].c<'C2002'?'Transfermarkt':'ESPN')+'. Clicca",
         "(t.mf&&DATA[S].c<'C2009'?`Moduli e ruoli: ${t.mf[0]} gar${t.mf[0]===1?'a':'e'} con il modulo dichiarato dai tabellini di siti storici dei club, ${t.mf[1]} ricostruit${t.mf[1]===1?'a':'e'} dalle posizioni abituali dei giocatori (solo dove la certezza stimata supera l\\'80%).`:'Moduli e ruoli dalle posizioni in campo delle formazioni '+(DATA[S].c<'C2002'?'Transfermarkt':DATA[S].c==='C2009'?'dello European Soccer Database':'ESPN')+'.')+' Clicca"),
        ("Le distinte UEFA di questa squadra sono incomplete (10 titolari) o senza ruoli", "Le distinte ESPN di questa squadra sono spesso incomplete o senza ruoli"),
        ("n.d. = per quella gara l\\'UEFA non dà le posizioni in campo", "n.d. = per quella gara la fonte non dà le posizioni in campo o la distinta è incompleta"),
        ("Arrivi e partenze dopo l'inizio della Champions", "Arrivi e partenze a campionato in corso"),
        ("'da inizio Champions'", "'da inizio campionato'"), ("' a fine Champions'", "' a fine campionato'"),
        ("<span class=\"note\">non indicato nelle distinte UEFA</span>", "<span class=\"note\">non indicato</span>"),
        ("stagion${P.r.length>1?'i':'e'} in Champions</p><h3 style=\"margin-top:14px\">In Champions League</h3>", "stagion${P.r.length>1?'i':'e'} in Serie A</p><h3 style=\"margin-top:14px\">In Serie A</h3>"),
    ]
    for a, b in rep: s = R(s, a, b)
    s = re.sub(r"\$\('#sub'\)\.textContent=`[^`]*`;",
               "$('#sub').textContent=`Tutte le squadre della Serie A dal ${DATA[0].l} alla stagione in corso: formazione tipo e modulo ricostruiti dalle formazioni di ogni partita, rosa con minuti e gol, carriera completa dei giocatori, classifiche e tabelloni. Scegli una stagione, una squadra o entrambe.`;", s)
    # ---- risultati di stagione: classifica ufficiale + tabellone
    s = re.sub(r"function seasonResults\(i\)\{.*?\n\}\nfunction grpPos", r'''function seasonResults(i){
  const s=DATA[i],R=s.res||{};let h='';
  const tn=c=>esc((teamOf(i,c)||{}).n||cname(c));
  if(R.tab&&R.tab.length){h+=`<div class="phase"><h3>Classifica${s.live?' <span class="live">(in corso)</span>':''}</h3><div class="tblwrap" style="max-width:720px"><table class="tbl box"><thead><tr><th>#</th><th class="l">Squadra</th><th>G</th><th>V</th><th>N</th><th>P</th><th>Gol</th><th>Diff.</th><th>Pt</th><th class="l"></th></tr></thead><tbody>${R.tab.map((r,k)=>`<tr class="click z${r[7]}${r[0]===T?' me':''}" data-t="${esc(r[0])}" data-si="${i}"><td>${k+1}</td><td class="l">${tn(r[0])}</td><td>${r[1]+r[2]+r[3]}</td><td>${r[1]}</td><td>${r[2]}</td><td>${r[3]}</td><td>${r[4]}-${r[5]}</td><td>${r[4]-r[5]>0?'+':''}${r[4]-r[5]}</td><td><b>${r[6]}</b>${r[8]?` <span class="note" title="Punti di penalizzazione">(−${r[8]})</span>`:''}</td><td class="l">${r[7]&&RESS[r[7]]&&!s.live?`<span class="badge ${r[7]}">${RESS[r[7]]}</span>`:''}</td></tr>`).join('')}</tbody></table></div>${R.tab.some(r=>r[8])||R.pen?`<div class="note" style="margin-top:8px"><b>Penalizzazioni</b> (tra parentesi in classifica i punti tolti)${R.pen?'<ul style="margin:4px 0 0 18px">'+R.pen.map(x=>`<li>${esc(x)}</li>`).join('')+'</ul>':''}</div>`:''}</div>`;}
  if(R.grid){const C=R.tab.map(r=>r[0]);const ab=c=>{const n=(teamOf(i,c)||{}).n||cname(c);return esc(n.length>10?n.slice(0,9)+'.':n)};
    h+=`<div class="phase"><h3>Tabellone</h3><p class="note" style="margin-bottom:6px">Righe = squadra di casa, colonne = squadra in trasferta. Passa sopra un risultato per la data.</p><div class="tblwrap"><table class="grid20"><thead><tr><th></th>${C.map(c=>`<th class="v${c===T?' me':''}">${ab(c)}</th>`).join('')}</tr></thead><tbody>${C.map(a=>`<tr class="${a===T?'me':''}"><th class="h">${tn(a)}</th>${C.map(b=>{if(a===b)return '<td class="x"></td>';const g=R.grid[a+'|'+b];return `<td class="${a===T||b===T?'me':''}" title="${g?fd(g[2]):''}">${g?g[0]+'-'+g[1]:''}</td>`}).join('')}</tr>`).join('')}</tbody></table></div></div>`;}
  if(R.note)h+=`<p class="note" style="margin-top:12px">${esc(R.note)}</p>`;
  return h||'<p class="note">Risultati non disponibili per questa stagione.</p>';
}
function grpPos''', s, count=1, flags=re.S)
    s = re.sub(r"function grpPos\(i,c\)\{.*?\n", "function grpPos(i,c){const t=teamOf(i,c);return t&&t.pos?t.pos+'°':''}\n", s, count=1, flags=re.S)
    # ---- storia del club
    s = R(s, "<p class=\"meta\">${L.length} stagioni nella fase finale · ${w}-${d}-${l} complessivo · ${tit} Champions vint${tit===1?'a':'e'} · ${fin} final${fin===1?'e':'i'} · moduli tipo:",
          "<p class=\"meta\">${L.length} stagioni in Serie A · ${w}-${d}-${l} complessivo · ${tit} scudett${tit===1?'o':'i'} · ${L.filter(i=>['C','L','Q'].includes(teamOf(i,c).r)).length} piazzamenti in zona Champions · moduli tipo:")
    s = R(s, "<th class=\"l\">Girone</th><th class=\"l\">Esito</th>", "<th class=\"l\">Pos.</th><th class=\"l\">Esito</th>")
    # ---- albo d'oro
    s = re.sub(r"function hall\(\)\{.*?\n", r'''function hall(){return `<div class="tblwrap"><table class="tbl box"><thead><tr><th class="l">Stagione</th><th class="l">Campione</th><th class="l">2ª</th><th class="l">3ª</th><th class="l">Retrocesse</th></tr></thead><tbody>${DATA.map((s,i)=>[s,i]).reverse().map(([s,i])=>{const by=p=>s.t.find(t=>t.pos===p);const c=by(1);const rr=s.t.filter(t=>t.r==='R').sort((a,b)=>a.pos-b.pos);return `<tr class="click" data-s="${i}"><td class="l">${s.l}</td><td class="l">${s.live?'<span class="live">in corso</span>'+(c?' · in testa '+esc(c.n):''):c?'<b>'+esc(c.n)+'</b>':'—'}</td><td class="l">${s.live?'':esc((by(2)||{}).n||'')}</td><td class="l">${s.live?'':esc((by(3)||{}).n||'')}</td><td class="l">${rr.map(t=>esc(t.n)).join(', ')}</td></tr>`}).join('')}</tbody></table></div>`}
''', s, count=1, flags=re.S)
    s = s.replace('@@let DATA=@@', J(data)).replace('@@const CLUB=@@', J(club)).replace('@@GEN@@', J(gen)).replace('@@GAPS@@', J(gaps))
    import pitchfix
    s = pitchfix.fix(s)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(s)
    leftover = [m.start() for m in re.finditer(r'Champions League vint|UEFA', s[s.find('<script>'):])]
    return leftover
