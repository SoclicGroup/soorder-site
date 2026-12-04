/* Vitrine publique d'un fournisseur SoOrder. */
(function () {
  var T = window.SO_T || function (s) { return s; }, P = window.SO_P || function (p) { return p; };
  var box = document.getElementById('v');
  // Page du fournisseur (soorder.ch/nom) : le contenu est déjà dans la page, le script le met à jour
  var stat = box.getAttribute('data-slug') || '';
  var slug = (new URLSearchParams(location.search).get('f') || stat).toLowerCase();
  // Article visé par le QR du catalogue PDF : mis en avant, avec un lien pour l'ouvrir dans l'app
  var pid = new URLSearchParams(location.search).get('p') || '';
  if (!/^[0-9a-f-]{36}$/.test(pid)) pid = '';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function safeImg(u) { return /^https:\/\/roamxurdzxeokuglmiji\.supabase\.co\//.test(u || '') ? u : null; }
  function chf(n) { return 'CHF ' + Number(n).toFixed(2); }
  if (!/^[a-z0-9-]{2,80}$/.test(slug)) { box.innerHTML = '<p class="dir-empty">' + T('Fournisseur introuvable.') + ' <a href="' + P('/annuaire') + '">' + T('Voir l’annuaire') + '</a></p>'; return; }
  fetch('https://roamxurdzxeokuglmiji.supabase.co/functions/v1/public-supplier?f=' + encodeURIComponent(slug))
    .then(function (r) { return r.ok ? r.json() : (r.status === 404 ? null : undefined); })
    .then(function (s) {
      if (!s || !s.name) { if (s === undefined && stat) return; box.innerHTML = '<p class="dir-empty">' + T('Cette vitrine n’est pas publiée.') + ' <a href="' + P('/annuaire') + '">' + T('Voir l’annuaire') + '</a></p>'; return; }
      if (!stat) document.title = s.name + ' — Soorder';
      var md = document.querySelector('meta[name="description"]'); if (md && !stat) md.setAttribute('content', s.name + T(' livre les restaurants') + (s.city ? T(' depuis ') + s.city : '') + T('. Catalogue et commande en ligne sur SoOrder.'));
      var join = 'https://pro.soorder.ch/#/inscription?f=' + encodeURIComponent(s.id);
      var meta = [s.category ? T(s.category) : null, s.city ? T('basé à ') + s.city : null, s.zones && s.zones.length ? T('livre ') + s.zones.join(', ') : null].filter(Boolean).join(', ');
      var info = [s.cutoff ? T('Commande avant ') + s.cutoff.slice(0, 5) + T(' pour le lendemain') : null, s.minOrder ? T('minimum ') + chf(s.minOrder) + T(' HT') : null, s.freeFrom ? T('livraison offerte dès ') + chf(s.freeFrom) + T(' HT') : null].filter(Boolean).join(', ');
      var cats = {}; (s.products || []).forEach(function (p) { (cats[p.category] = cats[p.category] || []).push(p); });
      var html = (safeImg(s.cover) ? '<div class="v-cover" style="background-image:url(\'' + esc(s.cover) + '\')"></div>' : '') +
        '<div class="v-head">' + (safeImg(s.logo) ? '<img src="' + esc(s.logo) + '" alt="">' : '') + '<h1>' + esc(s.name) + '</h1></div>' +
        (s.verified ? '<p class="v-ver"><span class="vbadge"><svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#00a866"/><path d="M7 12.5l3.2 3.2L17 9" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>' + T('Fournisseur vérifié') + '</span>' + T('Entreprise inscrite au registre du commerce : ') + esc([s.legalName, s.uid].filter(Boolean).join(', ')) + '</p>' : '') + '<p class="v-meta">' + esc(meta) + (info ? '<br>' + esc(info) + '.' : '') + '</p>' +
        '<div class="v-cta"><a class="btn-black" href="' + join + '">' + T('Commander sur SoOrder') + '</a>' + (s.website ? '<a class="btn-line" href="' + esc(/^https?:\/\//.test(s.website) ? s.website : 'https://' + s.website) + '" rel="noopener nofollow" target="_blank">' + T('Site web') + '</a>' : '') + '</div>';
      Object.keys(cats).sort().forEach(function (c) {
        html += '<h2 class="v-cat">' + esc(c) + '</h2><div class="v-grid">' + cats[c].map(function (p) {
          var img = safeImg(p.image);
          var hit = pid && p.id === pid;
          return '<div class="v-p' + (hit ? ' v-hit' : '') + '"' + (p.id ? ' id="p-' + esc(p.id) + '"' : '') + '><div class="ph"' + (img ? ' style="background-image:url(\'' + esc(img) + '\')"' : '') + '></div><div class="bd"><div class="nm">' + esc(p.name) + '</div>' +
            '<div class="sm">' + esc([p.pack, p.origin].filter(Boolean).join(', ')) + '</div>' +
            (p.price != null ? '<div class="pr">' + chf(p.price) + T(' HT') + ' / ' + esc(p.unit) + (p.promo ? ' <span class="sm">(−' + p.promo + ' %)</span>' : '') + '</div>' : '<div class="sm">' + T('Vendu au ') + esc(p.unit) + '</div>') + (hit ? '<a class="btn-black v-app" href="soorder://produit/' + esc(p.id) + '">' + T('Ouvrir dans l’app SoOrder') + '</a>' : '') + '</div></div>';
        }).join('') + '</div>';
      });
      if (!(s.products || []).length) html += '<p class="dir-empty">' + T('Catalogue en préparation.') + '</p>';
      box.innerHTML = html;
      if (pid) { var el = document.getElementById('p-' + pid); if (el) el.scrollIntoView({ block: 'center' }); }
    })
    .catch(function () { if (!stat) box.innerHTML = '<p class="dir-empty">' + T('Vitrine momentanément indisponible.') + '</p>'; });
})();
