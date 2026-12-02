/* Page de statut : état public du service (aucune donnée client). */
(function () {
  var T = window.SO_T || function (s) { return s; }, P = window.SO_P || function (p) { return p; };
  var URL = 'https://roamxurdzxeokuglmiji.supabase.co/rest/v1/rpc/public_status';
  var KEY = 'sb_publishable_jsdRts5CXY09WUZvNksKCw_jOQ0-5nk';
  var box = document.getElementById('sv'), sum = document.getElementById('sv-sum'), dot = document.getElementById('sv-dot'), at = document.getElementById('sv-at');
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function when(iso) { if (!iso) return T('jamais'); var d = new Date(iso); return d.toLocaleString(window.SO_LOCALE || 'fr-CH', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }); }
  function fresh(iso, hours) { return iso && (Date.now() - new Date(iso).getTime()) < hours * 3600000; }
  function row(name, text, state, label) { return '<div class="sv-row"><div><strong>' + esc(T(name)) + '</strong><span>' + esc(text) + '</span></div><span class="sv-pill ' + state + '">' + esc(T(label)) + '</span></div>'; }
  function render(s) {
    var rows = [], worst = 'ok';
    function bump(x) { if (x === 'down' || (x === 'warn' && worst === 'ok')) worst = x; }
    var m = s.maintenance || {};
    if (m.on) { bump('warn'); rows.push(row('Maintenance', m.message || T('Mise à jour en cours, le service revient dans quelques minutes.'), 'warn', 'En cours')); }
    rows.push(row('Application et site pro', T('Commandes, catalogue, livraisons, factures.'), m.on ? 'warn' : 'ok', m.on ? 'Maintenance' : 'Opérationnel'));
    rows.push(row('Base de données', T('Stockage des commandes et des comptes.'), 'ok', 'Opérationnel'));
    var t = s.selftest || {}, tOk = t.ok && fresh(t.at, 30);
    bump(tOk ? 'ok' : 'warn');
    rows.push(row('Contrôles automatiques', T('Une commande de test complète est passée chaque nuit. Dernier contrôle : ') + when(t.at) + '.', tOk ? 'ok' : 'warn', tOk ? 'Réussi' : 'À vérifier'));
    var b = s.backup || {}, bOk = b.ok && fresh(b.at, 30);
    bump(bOk ? 'ok' : 'warn');
    rows.push(row('Sauvegardes', T('Copie complète chaque nuit, relue pour vérifier qu’elle est restaurable. Dernière : ') + when(b.at) + '.', bOk ? 'ok' : 'warn', bOk ? 'À jour' : 'À vérifier'));
    box.innerHTML = rows.join('');
    dot.className = 'sv-dot ' + worst;
    sum.textContent = worst === 'ok' ? T('Tous les services fonctionnent normalement.') : m.on ? T('Maintenance en cours.') : T('Service opérationnel, un contrôle est en attente.');
    at.textContent = T('Vérifié le ') + when(s.now) + '.';
  }
  function load() {
    fetch(URL, { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json' }, body: '{}' })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(render)
      .catch(function () {
        dot.className = 'sv-dot down';
        sum.textContent = T('Le service ne répond pas pour le moment.');
        box.innerHTML = row('Application et site pro', T('Nous sommes prévenus automatiquement et intervenons.'), 'down', 'Perturbé');
        at.textContent = T('Dernier essai le ') + when(new Date().toISOString()) + '.';
      });
  }
  load();
  setInterval(load, 60000);
})();
