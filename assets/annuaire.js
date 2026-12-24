/* Annuaire public : fournisseurs actifs sur SoOrder. */
(function () {
  var T = window.SO_T || function (s) { return s; }, P = window.SO_P || function (p) { return p; };
  var URL = 'https://roamxurdzxeokuglmiji.supabase.co/functions/v1/public-directory';
  var box = document.getElementById('dir'), q = document.getElementById('dir-q'), cat = document.getElementById('dir-cat');
  // Pages par ville ou par catégorie : filtre fixé par la page
  var fSpec = box.getAttribute('data-spec') || '', fCat = (box.getAttribute('data-cat') || '').split(',').filter(Boolean), fZone = box.getAttribute('data-zone') || '', fNpa = (box.getAttribute('data-npa') || '').split(',').filter(Boolean);
  var all = [], sec = box.closest('.gd-dir');
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function norm(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function safeImg(u) { return /^https:\/\/roamxurdzxeokuglmiji\.supabase\.co\//.test(u || '') ? u : null; }
  function chf(n) { return 'CHF ' + Number(n).toFixed(0); }
  function render() {
    var t = q ? norm(q.value.trim()) : '', c = cat ? cat.value : '';
    var list = all.filter(function (s) {
      if (c && s.category !== c) return false;
      if (fSpec && (s.specs || []).indexOf(fSpec) < 0) return false;
      if (fCat.length && !fCat.some(function (k) { return norm(s.category).indexOf(k) >= 0; })) return false;
      if (fZone) {
        var zs = (s.zones || []).map(norm), city = norm(fZone).split(' et ');
        var ok = !zs.length || zs.some(function (z) { return city.some(function (cn) { return z.indexOf(cn) >= 0; }) || /suisse romande|romandie|toute la suisse/.test(z) || fNpa.some(function (n) { return z.replace(/[^0-9 ]/g, ' ').split(' ').some(function (d) { return d && d.indexOf(n) === 0; }); }); });
        if (!ok) return false;
      }
      if (!t) return true;
      return norm(s.name + ' ' + (s.category || '') + ' ' + (s.zones || []).join(' ')).indexOf(t) >= 0;
    });
    if (sec) {  // guides : cette partie n'existe que s'il y a des fournisseurs
      sec.hidden = !list.length; if (sec.hidden) return;
      if (!sec.querySelector('h2')) { var h = document.createElement('h2'); h.textContent = sec.getAttribute('data-h'); sec.insertBefore(h, sec.firstChild); }
    }
    if (!list.length) { box.innerHTML = '<p class="dir-empty">' + (fCat.length || fZone || fSpec ? T('Pas encore de fournisseur référencé ici.') + ' <a href="' + P('/annuaire') + '" style="text-decoration:underline">' + T('Voir tous les fournisseurs') + '</a>, ' + T('ou invitez le vôtre depuis l’app.') : all.length ? T('Aucun fournisseur ne correspond à votre recherche.') : T('Les premiers fournisseurs arrivent bientôt.')) + '</p>'; return; }
    box.innerHTML = list.map(function (s) {
      var cover = safeImg(s.cover), logo = safeImg(s.logo);
      var meta = [];
      if (s.zones && s.zones.length) meta.push(T('Livre : ') + esc(s.zones.join(', ')));
      if (s.minOrder) meta.push(T('Minimum ') + chf(s.minOrder) + T(' HT'));
      if (s.freeFrom) meta.push(T('Livraison offerte dès ') + chf(s.freeFrom) + T(' HT'));
      var href = s.showcase && s.slug ? P('/' + encodeURIComponent(s.slug)) : null;
      return (href ? '<a href="' + href + '" style="display:contents">' : '') + '<article class="dsup"><div class="dsup-cover"' + (cover ? ' style="background-image:url(\'' + esc(cover) + '\')"' : '') + '></div><div class="dsup-body">' +
        '<div class="dsup-name">' + (logo ? '<img src="' + esc(logo) + '" alt="">' : '') + '<span>' + esc(s.name) + '</span>' + (s.verified ? ' <span class="vbadge" title="' + T('Entreprise inscrite au registre du commerce') + '"><svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#00a866"/><path d="M7 12.5l3.2 3.2L17 9" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>' + T('Vérifié') + '</span>' : '') + '</div>' +
        (s.category ? '<div class="dsup-cat">' + esc(T(s.category)) + '</div>' : '') +
        (meta.length ? '<div class="dsup-meta">' + meta.join('<br>') + '</div>' : '') + (href ? '<div class="dsup-cat" style="text-decoration:underline">' + T('Voir le catalogue') + '</div>' : '') + '</div></article>' + (href ? '</a>' : '');
    }).join('');
  }
  function charger() { fetch(URL).then(function (r) { return r.ok ? r.json() : []; }).then(function (d) {
    all = Array.isArray(d) ? d : [];
    var cats = []; all.forEach(function (s) { if (s.category && cats.indexOf(s.category) < 0) cats.push(s.category); });
    if (cat) cats.sort().forEach(function (c) { var o = document.createElement('option'); o.value = c; o.textContent = T(c); cat.appendChild(o); });
    render();
  }).catch(function () { if (!sec) box.innerHTML = '<p class="dir-empty">' + T('Annuaire momentanément indisponible. Réessayez dans quelques minutes.') + '</p>'; }); }
  // Dans un guide, la liste passe après tout le reste : la page s'affiche d'abord
  function plusTard() { (window.requestIdleCallback || function (f) { setTimeout(f, 600); })(charger); }
  if (!sec) charger(); else if (document.prerendering) document.addEventListener('prerenderingchange', plusTard, { once: true }); else plusTard();
  if (q) q.addEventListener('input', render); if (cat) cat.addEventListener('change', render);
})();
