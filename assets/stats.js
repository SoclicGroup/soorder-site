/* Statistiques de visite sans cookie : on compte la page, la langue et la provenance (nom de domaine), rien d'autre.
   Pas d'identifiant, pas de stockage sur l'appareil. Respecte « Ne pas me suivre » et le contrôle de confidentialité du navigateur. */
(function () {
  if (!/(^|\.)soorder\.ch$/.test(location.hostname)) return;
  if (navigator.webdriver || navigator.doNotTrack === '1' || navigator.globalPrivacyControl) return;
  var API = 'https://roamxurdzxeokuglmiji.supabase.co/rest/v1/rpc/site_hit';
  var KEY = 'sb_publishable_jsdRts5CXY09WUZvNksKCw_jOQ0-5nk';
  var L = (document.documentElement.lang || 'fr').slice(0, 2);
  var utm = (location.search.match(/[?&]utm_source=([a-z0-9._-]{1,60})/i) || [])[1];
  var ref = '';
  try { var h = new URL(document.referrer).hostname.replace(/^www\./, ''); if (!/(^|\.)soorder\.ch$/.test(h)) ref = h; } catch (e) { /* pas de provenance */ }
  var source = (utm || ref || 'direct').toLowerCase();
  function hit(ev) {
    try {
      fetch(API, { method: 'POST', keepalive: true, headers: { apikey: KEY, 'content-type': 'application/json' },
        body: JSON.stringify({ p_path: location.pathname.toLowerCase(), p_lang: L, p_source: source, p_event: ev }) }).catch(function () { /* */ });
    } catch (e) { /* */ }
  }
  // Page préparée d'avance par le navigateur : comptée seulement quand elle est vraiment ouverte
  if (document.prerendering) document.addEventListener('prerenderingchange', function () { hit('view'); }, { once: true }); else hit('view');
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a');
    if (a && /^https:\/\/(pro\.soorder\.ch\/#\/inscription|apps\.apple\.com|play\.google\.com)/.test(a.href)) hit('signup');
  }, true);
  document.addEventListener('submit', function (e) { if (e.target && /formspree\.io/.test(e.target.action || '')) hit('form'); }, true);
})();
