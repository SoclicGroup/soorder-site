/* Bannière d'information (incident, fêtes, fermeture), activée depuis l'administration SoOrder. Rien ne s'affiche quand elle est éteinte. */
(function () {
  var URL = 'https://roamxurdzxeokuglmiji.supabase.co/rest/v1/rpc/public_site_banner';
  var KEY = 'sb_publishable_jsdRts5CXY09WUZvNksKCw_jOQ0-5nk';
  var L = (document.documentElement.lang || 'fr').slice(0, 2);
  var CLOSE = { fr: 'Fermer', de: 'Schliessen', it: 'Chiudi', en: 'Close', pt: 'Fechar', es: 'Cerrar' }[L] || 'Fermer';
  function show(b) {
    if (!b || !b.fr) return;
    var text = b[L] || b.fr, id = 'soorder_banner_' + text.length + '_' + text.slice(0, 20);
    try { if (sessionStorage.getItem(id)) return; } catch (e) { /* stockage indisponible */ }
    var alert = b.kind === 'alerte';
    var bar = document.createElement('div');
    bar.setAttribute('role', alert ? 'alert' : 'status');
    bar.style.cssText = 'position:relative;z-index:70;display:flex;align-items:center;gap:12px;justify-content:center;padding:10px 48px 10px 16px;font:600 15px/1.45 Montserrat,system-ui,sans-serif;text-align:center;' +
      (alert ? 'background:#b42318;color:#fff' : 'background:#00d782;color:#000');
    var span = document.createElement('span'); span.textContent = text; bar.appendChild(span);
    var x = document.createElement('button'); x.type = 'button'; x.setAttribute('aria-label', CLOSE); x.textContent = '×';
    x.style.cssText = 'position:absolute;right:10px;top:50%;transform:translateY(-50%);background:none;border:0;color:inherit;font-size:22px;line-height:1;cursor:pointer;padding:4px 8px';
    x.addEventListener('click', function () { bar.remove(); try { sessionStorage.setItem(id, '1'); } catch (e) { /* */ } });
    bar.appendChild(x);
    document.body.insertBefore(bar, document.body.firstChild);
  }
  try {
    fetch(URL, { method: 'POST', headers: { apikey: KEY, 'content-type': 'application/json' }, body: '{}' })
      .then(function (r) { return r.ok ? r.json() : null; }).then(show).catch(function () { /* le site reste utilisable */ });
  } catch (e) { /* navigateur ancien */ }
  // Site installable et consultable hors ligne (sw.js)
  if ('serviceWorker' in navigator && location.protocol === 'https:') {
    window.addEventListener('load', function () { navigator.serviceWorker.register('/sw.js').catch(function () { /* sans effet */ }); });
  }
})();
