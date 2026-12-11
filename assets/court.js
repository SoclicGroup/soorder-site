/* Chargé par la page 404, avant qu'elle s'affiche. Trois rattrapages, dans l'ordre :
   1. adresse mal tapée ou ancienne forme (barre finale, majuscules, .html) : si la page existe sous sa forme propre, on y va ;
   2. lien court soorder.ch/nom-du-fournisseur : si une vitrine publiée porte ce nom, on l'ouvre ;
   3. adresse inconnue dans /de/, /it/, /en/, /es/ ou /pt/ : la page « introuvable » s'affiche dans cette langue.
   Sinon la page « introuvable » reste affichée telle quelle. */
(function () {
  var doc = document.documentElement, path = location.pathname, shown = false;
  var lang = (path.match(/^\/(de|it|en|es|pt)(?:\/|$)/i) || [])[1];
  lang = lang ? lang.toLowerCase() : '';
  doc.style.visibility = 'hidden';
  function show() {
    if (shown) return; shown = true;
    // La page 404 servie par défaut est en français : dans un dossier de langue, on affiche celle de la langue.
    if (lang && !/\/404\/?$/.test(path) && (doc.getAttribute('lang') || 'fr').slice(0, 2) === 'fr') { location.replace('/' + lang + '/404'); return; }
    doc.style.visibility = '';
  }
  setTimeout(show, 2500);

  function supplier() {
    var m = path.toLowerCase().match(/^\/(?:(de|it|en|es|pt)\/)?([a-z0-9][a-z0-9-]{1,79})\/?$/);
    if (!m || m[2] === '404') return show();
    var lg = m[1] ? '/' + m[1] : '', slug = m[2];
    fetch('https://roamxurdzxeokuglmiji.supabase.co/functions/v1/public-supplier?f=' + encodeURIComponent(slug))
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (s) { if (s && s.name) location.replace(lg + '/vitrine?f=' + encodeURIComponent(slug) + location.search.replace(/^\?/, '&')); else show(); })
      .catch(show);
  }

  // Forme propre de l'adresse : minuscules, sans barre finale, sans .html ni /index
  var clean = path.toLowerCase().replace(/\/{2,}/g, '/').replace(/\/+$/, '').replace(/\.html?$/, '').replace(/\/index$/, '');
  if (/^\/(de|it|en|pt|es)$/.test(clean)) clean += '/';
  if (!clean) clean = '/';
  if (clean !== path && /^\/[a-z0-9\/_-]*$/.test(clean)) {
    fetch(clean, { method: 'HEAD' })
      .then(function (r) { if (r.ok) location.replace(clean + location.search + location.hash); else supplier(); })
      .catch(supplier);
  } else supplier();
})();
