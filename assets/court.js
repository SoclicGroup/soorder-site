/* Liens courts : soorder.ch/nom-du-fournisseur ouvre sa vitrine. Chargé par la page 404 : si l'adresse correspond
   à une vitrine publiée, on y va ; sinon la page « introuvable » reste affichée. */
(function () {
  var m = location.pathname.match(/^\/(?:(de|it|en)\/)?([a-z0-9][a-z0-9-]{1,79})\/?$/);
  if (!m) return;
  var lg = m[1] ? '/' + m[1] : '', slug = m[2];
  document.documentElement.style.visibility = 'hidden';
  var show = function () { document.documentElement.style.visibility = ''; };
  setTimeout(show, 2500);
  fetch('https://roamxurdzxeokuglmiji.supabase.co/functions/v1/public-supplier?f=' + encodeURIComponent(slug))
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (s) { if (s && s.name) location.replace(lg + '/vitrine?f=' + encodeURIComponent(slug) + location.search.replace(/^\?/, '&')); else show(); })
    .catch(show);
})();
