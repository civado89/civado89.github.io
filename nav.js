/* Navigazione comune delle pagine dei progetti (soprattutto da telefono).
   - "← Tutti i progetti": se si arriva dal menu della TV ci torna con la cronologia,
     cosi lo swipe indietro dal menu non riporta dentro il progetto.
   - NAV.sync(url): ogni cambio di vista (stagione, squadra) diventa una tappa della cronologia,
     quindi indietro (o lo swipe dal bordo sinistro) torna alla vista precedente.
   - Pannelli e finestre (data-overlay="#id", data-open="classe"): aperti sono una tappa della cronologia,
     indietro li chiude. Sul telefono il pannello laterale diventa la pagina: scorre con la pagina,
     quindi il tap in cima allo schermo (iPhone) torna su anche li.
   Si include nel <head> con <script src="../nav.js" data-overlay="#panel" data-open="open"></script>. */
(function () {
  var me = document.currentScript;
  var OV = me && me.getAttribute('data-overlay');
  var OPEN = (me && me.getAttribute('data-open')) || 'open';
  var FULL = me && me.getAttribute('data-full'); // pannello che sul telefono diventa la pagina
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  var st = function () { return history.state || {}; };
  var d = function () { return st().d || 0; };
  function save(extra) { // ricorda la posizione della vista che si sta lasciando
    var s = {}, o = st(), k;
    for (k in o) s[k] = o[k];
    s.y = window.scrollY;
    for (k in extra) s[k] = extra[k];
    history.replaceState(s, '');
  }
  if (FULL && OV) {
    var css = document.createElement('style');
    css.textContent = '@media (max-width:560px){html.nav-full body>*:not(' + OV + '){display:none!important}' +
      'html.nav-full ' + OV + '{position:relative!important;inset:auto!important;transform:none!important;transition:none!important;width:auto!important;min-height:100vh;box-shadow:none!important;overflow-x:auto!important;overflow-y:visible!important}}';
    document.head.appendChild(css);
  }
  var NAV = window.NAV = {
    sync: function (url) {
      var a = new URL(url, location.href).href;
      if (a === location.href) return;
      if (st().ov) { history.replaceState({ d: d() }, '', url); return; } // dal pannello a una vista: prende il posto del pannello
      save({});
      history.pushState({ d: d() + 1 }, '', url);
    }
  };
  // indietro/avanti: riporta la pagina dove la si era lasciata (dopo che la pagina ha ridisegnato la vista)
  window.addEventListener('popstate', function () {
    var y = st().y;
    setTimeout(function () { if (y != null) window.scrollTo(0, y); }, 0);
  });

  document.addEventListener('DOMContentLoaded', function () {
    // "← Tutti i progetti"
    var back = document.querySelectorAll('a[href="../?menu"]');
    var ref = null;
    try { ref = document.referrer ? new URL(document.referrer) : null; } catch (e) {}
    var home = new URL('../', location.href);
    var fromMenu = ref && ref.origin === location.origin && ref.pathname === home.pathname;
    Array.prototype.forEach.call(back, function (a) {
      a.addEventListener('click', function (e) {
        if (!fromMenu || e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        history.go(-(d() + 1));
      });
    });

    if (!OV) return;
    var el = document.querySelector(OV);
    if (!el) return;
    var isOpen = function () { return el.classList.contains(OPEN); };
    var mq = window.matchMedia('(max-width: 560px)');
    var full = function () { return FULL && mq.matches; };
    var was = isOpen(), y0 = 0;
    function onChange() {
      var now = isOpen();
      if (now === was) return;
      was = now;
      if (now) {
        if (!st().ov) { save({}); history.pushState({ d: d() + 1, ov: 1 }, ''); }
        if (full()) { y0 = window.scrollY; document.documentElement.classList.add('nav-full'); window.scrollTo(0, 0); }
      } else {
        if (document.documentElement.classList.contains('nav-full')) {
          document.documentElement.classList.remove('nav-full');
          window.scrollTo(0, y0);
        }
        if (st().ov) history.back(); // chiuso con la × o con Esc: si toglie la tappa del pannello
      }
    }
    new MutationObserver(onChange).observe(el, { attributes: true, attributeFilter: ['class'] });
    window.addEventListener('popstate', function () {
      if (isOpen() && !st().ov) { el.classList.remove(OPEN); }
      else if (!isOpen() && st().ov) { history.back(); } // tappa di un pannello gia chiuso: si salta
    });
  });
})();
