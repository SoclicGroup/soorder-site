/* Passage d'une page à l'autre sans attente.
   Chrome, Edge et Android préparent la page visée grâce aux règles écrites dans chaque page (<script type="speculationrules">).
   Safari (iPhone, iPad) et Firefox ne les lisent pas encore : ici, la page est chargée dès que le doigt ou la souris touche le lien,
   et les liens visibles sont préparés quand la page est au repos (six au plus).
   Rien n'est préparé en économie de données ni sur une connexion lente. Rien n'est compté ni envoyé. */
(function () {
  var d = document, w = window, c = navigator.connection || {};
  if (c.saveData || /2g/.test(c.effectiveType || '')) return;
  var regles = w.HTMLScriptElement && HTMLScriptElement.supports && HTMLScriptElement.supports('speculationrules');
  var vus = {}, n = 0, pro = false;
  function cible(e) { var a = e.target && e.target.closest && e.target.closest('a[href]'); return a || null; }
  function adresse(a) {
    if (a.hasAttribute('download') || (a.target && a.target !== '_self') || a.origin !== location.origin) return null;
    if (a.pathname === location.pathname || /^\/(modeles|assets)\/|\/(merci|paiement|statut|hors-ligne)$|\.[a-z0-9]{2,5}$/i.test(a.pathname)) return null;
    return a.origin + a.pathname + a.search;
  }
  function prepare(a) {
    // L'espace pro : la connexion est ouverte d'avance
    if (!pro && a.hostname === 'pro.soorder.ch') { pro = true; var l = d.createElement('link'); l.rel = 'preconnect'; l.href = 'https://pro.soorder.ch'; d.head.appendChild(l); return; }
    if (regles) return;
    var u = adresse(a); if (!u || vus[u]) return; vus[u] = 1;
    fetch(u, { credentials: 'same-origin', priority: 'low' }).then(function (r) { return r.text(); }).catch(function () { delete vus[u]; });
  }
  d.addEventListener('touchstart', function (e) { var a = cible(e); if (a) prepare(a); }, { passive: true, capture: true });
  var t = null;
  d.addEventListener('mouseover', function (e) { var a = cible(e); clearTimeout(t); if (a) t = setTimeout(function () { prepare(a); }, 65); }, { passive: true });
  d.addEventListener('focusin', function (e) { var a = cible(e); if (a) prepare(a); });
  if (regles || !('IntersectionObserver' in w)) return;
  w.addEventListener('load', function () {
    setTimeout(function () {
      var o = new IntersectionObserver(function (es) {
        es.forEach(function (x) { if (!x.isIntersecting || n >= 6) return; o.unobserve(x.target); if (adresse(x.target)) { n++; prepare(x.target); } });
        if (n >= 6) o.disconnect();
      });
      [].forEach.call(d.querySelectorAll('header a[href^="/"], section a[href^="/"]'), function (a) { if (a.getClientRects().length) o.observe(a); });
    }, 1800);
  });
})();
