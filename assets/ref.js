/* Lien de parrainage sur le site : soorder.ch/?ref=CODE garde le code 30 jours sur cet appareil
   et l'ajoute aux liens d'inscription, pour que le parrain ou l'ambassadeur soit bien crédité. */
(function () {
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
  if (!code) return;
  function tag(a) {
    var h = a.getAttribute('href') || '';
    if (h.indexOf('https://pro.soorder.ch/#/inscription') !== 0 || /[?&]ref=/.test(h)) return;
    a.setAttribute('href', h + (h.indexOf('?') >= 0 ? '&' : '?') + 'ref=' + code);
  }
  // Formulaires (devenir fournisseur, inviter mon fournisseur) : le code part avec la demande
  function forms() {
    [].forEach.call(document.querySelectorAll('form[action^="https://formspree.io/"]'), function (f) {
      if (f.querySelector('input[name="code_parrainage"]')) return;
      var i = document.createElement('input'); i.type = 'hidden'; i.name = 'code_parrainage'; i.value = code; f.appendChild(i);
    });
  }
  function all() { [].forEach.call(document.querySelectorAll('a[href^="https://pro.soorder.ch/#/inscription"]'), tag); forms(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', all); else all();
  // Liens ajoutés plus tard (vitrine, annuaire)
  document.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a'); if (a) tag(a); }, true);
})();
