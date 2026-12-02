/* Prix de gros publics : articles des vitrines publiques des fournisseurs (prix affichés par le fournisseur). */
(function () {
  var T = window.SO_T || function (s) { return s; }, P = window.SO_P || function (p) { return p; };
  var box = document.getElementById('prices'); if (!box) return;
  var terms = (box.getAttribute('data-terms') || '').split('|').filter(Boolean);
  var URL = 'https://roamxurdzxeokuglmiji.supabase.co/rest/v1/rpc/public_prices';
  var KEY = 'sb_publishable_jsdRts5CXY09WUZvNksKCw_jOQ0-5nk';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function chf(n) { return 'CHF ' + Number(n).toFixed(2); }
  fetch(URL, { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_terms: terms }) })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (rows) {
      if (!Array.isArray(rows) || !rows.length) { box.innerHTML = '<p class="dir-empty">' + T('Aucun prix publié pour ce produit pour le moment.') + ' <a href="' + P('/annuaire') + '">' + T('Voir l’annuaire') + '</a></p>'; return; }
      // Résumé sur l'unité la plus fréquente (kg, pièce…)
      var count = {}; rows.forEach(function (r) { count[r.unit] = (count[r.unit] || 0) + 1; });
      var unit = Object.keys(count).sort(function (a, b) { return count[b] - count[a]; })[0];
      var ps = rows.filter(function (r) { return r.unit === unit; }).map(function (r) { return Number(r.price); }).sort(function (a, b) { return a - b; });
      var med = ps.length % 2 ? ps[(ps.length - 1) / 2] : (ps[ps.length / 2 - 1] + ps[ps.length / 2]) / 2;
      var html = '<div class="pr-sum"><div><b>' + chf(ps[0]) + '</b><span>' + T('Le moins cher') + ' / ' + esc(unit) + '</span></div><div><b>' + chf(med) + '</b><span>' + T('Prix médian') + ' / ' + esc(unit) + '</span></div><div><b>' + rows.length + '</b><span>' + T('Offres comparées') + '</span></div></div>';
      html += '<table class="pr-table"><thead><tr><th>' + T('Article') + '</th><th>' + T('Fournisseur') + '</th><th class="hide-s">' + T('Conditionnement') + '</th><th style="text-align:right">' + T('Prix HT') + '</th></tr></thead><tbody>';
      rows.forEach(function (r) {
        var sup = r.slug ? '<a href="' + P('/vitrine') + '?f=' + encodeURIComponent(r.slug) + '">' + esc(r.supplier) + '</a>' : esc(r.supplier);
        html += '<tr><td>' + esc(r.product) + (r.origin ? '<br><span style="color:#5f6661;font-size:13px">' + esc(r.origin) + '</span>' : '') + '</td><td>' + sup + '</td><td class="hide-s">' + esc(r.pack || '') + '</td><td class="num">' + chf(r.price) + ' / ' + esc(r.unit) + (r.promo ? '<br><span style="color:#0a7d4f;font-size:13px">−' + r.promo + ' %</span>' : '') + '</td></tr>';
      });
      box.innerHTML = html + '</tbody></table>';
    })
    .catch(function () { box.innerHTML = '<p class="dir-empty">' + T('Prix momentanément indisponibles. Réessayez dans quelques minutes.') + '</p>'; });
})();
