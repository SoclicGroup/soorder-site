/* Service worker du site soorder.ch : le site s'installe sur l'écran d'accueil et reste consultable hors ligne.
   Pages : le réseau d'abord, la dernière version gardée sinon. Fichiers du site : le cache d'abord.
   Annuaire et vitrines : la dernière réponse est gardée pour être affichée hors ligne. Rien d'autre n'est mis en cache. */
var V = 'soorder-v1';
var CORE = ['/', '/annuaire', '/vitrine', '/hors-ligne', '/de/hors-ligne', '/it/hors-ligne', '/en/hors-ligne', '/assets/fonts/montserrat-latin.woff', '/assets/annuaire.js', '/assets/vitrine.js', '/assets/i18n.js', '/assets/logo-noir.svg', '/icon-192.png'];
var API = /^https:\/\/roamxurdzxeokuglmiji\.supabase\.co\/functions\/v1\/(public-directory|public-supplier)/;

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(V).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k !== V; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  var r = e.request;
  if (r.method !== 'GET') return;
  var url = new URL(r.url);
  // Annuaire et vitrines : réseau d'abord, dernière réponse gardée
  if (API.test(r.url)) {
    e.respondWith(fetch(r).then(function (res) { if (res.ok) { var copy = res.clone(); caches.open(V).then(function (c) { c.put(r, copy); }); } return res; })
      .catch(function () { return caches.match(r); }));
    return;
  }
  if (url.origin !== location.origin) return;
  // Pages : réseau d'abord, puis la copie gardée, puis la page hors ligne
  if (r.mode === 'navigate') {
    e.respondWith(fetch(r).then(function (res) { if (res.ok) { var copy = res.clone(); caches.open(V).then(function (c) { c.put(r, copy); }); } return res; })
      .catch(function () { return caches.match(r).then(function (m) { var lg = (url.pathname.match(/^\/(de|it|en)\//) || [])[1]; return m || caches.match(lg ? '/' + lg + '/hors-ligne' : '/hors-ligne'); }); }));
    return;
  }
  // Fichiers du site : cache d'abord, mis à jour en arrière-plan
  if (/^\/(assets\/|icon-|favicon|apple-touch)/.test(url.pathname)) {
    e.respondWith(caches.match(r).then(function (m) {
      var net = fetch(r).then(function (res) { if (res.ok) { var copy = res.clone(); caches.open(V).then(function (c) { c.put(r, copy); }); } return res; });
      return m || net;
    }));
  }
});
