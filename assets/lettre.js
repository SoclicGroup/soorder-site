/* Lettre mensuelle des restaurateurs : inscription (double confirmation par e-mail), et page /lettre qui traite
   les liens reçus par e-mail (?c=jeton pour confirmer, ?d=jeton pour se désinscrire). Aucun cookie. */
(function () {
  var API = 'https://roamxurdzxeokuglmiji.supabase.co/rest/v1/rpc/';
  var KEY = 'sb_publishable_jsdRts5CXY09WUZvNksKCw_jOQ0-5nk';
  function rpc(fn, body) {
    return fetch(API + fn, { method: 'POST', headers: { apikey: KEY, 'content-type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); });
  }
  function show(box, k) {
    var els = box.querySelectorAll('[data-k]');
    for (var i = 0; i < els.length; i++) els[i].hidden = els[i].getAttribute('data-k') !== k;
  }
  var pageLang = (document.documentElement.lang || 'fr').slice(0, 2);
  var forms = document.querySelectorAll('form.nl-form');
  for (var i = 0; i < forms.length; i++) (function (f) {
    var box = f.parentNode;
    var sel = f.querySelector('select');
    if (sel && sel.querySelector('option[value="' + pageLang + '"]')) sel.value = pageLang;
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var em = f.querySelector('input[type=email]');
      var v = (em.value || '').trim();
      if (!v || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) { show(box, 'invalide'); em.setAttribute('aria-invalid', 'true'); em.focus(); return; }
      em.removeAttribute('aria-invalid');
      var btn = f.querySelector('button'); btn.disabled = true;
      var hp = f.querySelector('.nl-hp input');
      rpc('newsletter_subscribe', { p_email: v, p_lang: sel ? sel.value : pageLang, p_source: f.getAttribute('data-src') || location.pathname, p_hp: hp ? hp.value : '' })
        .then(function (r) { show(box, r === 'invalide' ? 'invalide' : r === 'ok' ? 'ok' : 'erreur'); if (r === 'ok') em.value = ''; })
        .catch(function () { show(box, 'erreur'); })
        .then(function () { btn.disabled = false; });
    });
  })(forms[i]);

  var st = document.querySelector('.nl-status');
  if (!st) return;
  var q = new URLSearchParams(location.search), c = q.get('c'), d = q.get('d');
  if (!c && !d) return;
  st.hidden = false; show(st, 'attente');
  rpc(c ? 'newsletter_confirm' : 'newsletter_unsubscribe', { p_token: c || d })
    .then(function (r) { show(st, r === 'ok' ? (c ? 'confirme' : 'desinscrit') : 'inconnu'); })
    .catch(function () { show(st, 'erreur'); });
  try { history.replaceState(null, '', location.pathname); } catch (e) { /* rien */ }
})();
