/* Liens vers l'espace pro (pro.soorder.ch).
   1. Langue : depuis une page en allemand, en italien, en anglais, en espagnol ou en portugais, le lien porte lang=de, it, en, es ou pt :
      l'inscription et la connexion s'ouvrent dans la langue que le visiteur lisait, même si son navigateur est dans une autre.
   2. Parrainage : soorder.ch/?ref=CODE garde le code 30 jours sur cet appareil et l'ajoute aux liens d'inscription,
      pour que le parrain ou l'ambassadeur soit bien crédité. */
(function () {
  var PRO = 'https://pro.soorder.ch/', SIGNUP = PRO + '#/inscription';
  var lg = (document.documentElement.getAttribute('lang') || '').slice(0, 2).toLowerCase();
  if (lg !== 'de' && lg !== 'it' && lg !== 'en' && lg !== 'es' && lg !== 'pt') lg = '';

  var KEY = 'soorder_ref', DAYS = 30, code = null;
  var m = location.search.match(/[?&]ref=([A-Za-z0-9]{6,12})(?:&|$)/);
  try {
    if (m) {
      code = m[1];
      localStorage.setItem(KEY, JSON.stringify({ c: code, t: Date.now() }));
    } else {
      var v = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (v && /^[A-Za-z0-9]{6,12}$/.test(v.c) && Date.now() - v.t < DAYS * 86400000) code = v.c; else localStorage.removeItem(KEY);
    }
  } catch (e) { if (m) code = m[1]; }
  if (!lg && !code) return;

  // Ajoute k=v aux paramètres placés après le # (là où l'espace pro les lit), une seule fois
  function add(h, k, v) {
    if (new RegExp('[?&]' + k + '=').test(h)) return h;
    var i = h.indexOf('#');
    if (i < 0) return h + (h.indexOf('?') >= 0 ? '&' : '?') + k + '=' + v;
    return h + (h.indexOf('?', i) >= 0 ? '&' : '?') + k + '=' + v;
  }
  function tag(a) {
    var o = a.getAttribute('href') || '', h = o;
    if (h.indexOf(PRO) !== 0) return;
    if (lg) h = add(h, 'lang', lg);
    if (code && h.indexOf(SIGNUP) === 0) h = add(h, 'ref', code);
    if (h !== o) a.setAttribute('href', h);
  }
  // Formulaires (devenir fournisseur, inviter mon fournisseur) : le code part avec la demande
  function forms() {
    if (!code) return;
    [].forEach.call(document.querySelectorAll('form[action^="https://formspree.io/"]'), function (f) {
      if (f.querySelector('input[name="code_parrainage"]')) return;
      var i = document.createElement('input'); i.type = 'hidden'; i.name = 'code_parrainage'; i.value = code; f.appendChild(i);
    });
  }
  function all() { [].forEach.call(document.querySelectorAll('a[href^="' + PRO + '"]'), tag); forms(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', all); else all();
  // Liens ajoutés plus tard (vitrine, annuaire)
  document.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a'); if (a) tag(a); }, true);
})();
